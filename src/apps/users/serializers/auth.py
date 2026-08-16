import hashlib
import hmac
import time
from urllib.parse import parse_qsl

from django.conf import settings
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework.exceptions import AuthenticationFailed
from django.contrib.auth import get_user_model
from src.apps.users.models import TelegramProfile

User = get_user_model()

# How long an initData payload is considered fresh, to prevent replay
INIT_DATA_MAX_AGE = 60 * 5  # 5 minutes


def validate_telegram_init_data(init_data: str, bot_token: str) -> dict:
    """
    Verifies Telegram WebApp initData per Telegram's documented algorithm:
    https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app
    """
    try:
        parsed = dict(parse_qsl(init_data, strict_parsing=True))
    except ValueError:
        raise AuthenticationFailed("Malformed init data.")

    received_hash = parsed.pop("hash", None)
    if not received_hash:
        raise AuthenticationFailed("Missing hash in init data.")

    # Build the data-check-string: all remaining fields, sorted, joined with \n
    data_check_string = "\n".join(
        f"{k}={v}" for k, v in sorted(parsed.items())
    )

    secret_key = hmac.new(
        key=b"WebAppData",
        msg=bot_token.encode(),
        digestmod=hashlib.sha256,
    ).digest()

    computed_hash = hmac.new(
        key=secret_key,
        msg=data_check_string.encode(),
        digestmod=hashlib.sha256,
    ).hexdigest()

    if not hmac.compare_digest(computed_hash, received_hash):
        raise AuthenticationFailed("Invalid Telegram signature.")

    auth_date = parsed.get("auth_date")
    if not auth_date or (time.time() - int(auth_date)) > INIT_DATA_MAX_AGE:
        raise AuthenticationFailed("Init data expired, please reopen the app.")

    return parsed  # contains 'user' (JSON string), 'auth_date', etc.


class TelegramTokenObtainSerializer(TokenObtainPairSerializer):
    init_data = serializers.CharField(write_only=True)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields.pop('username', None)
        self.fields.pop('password', None)

    def validate(self, attrs):
        import json

        init_data = attrs.get("init_data")
        parsed = validate_telegram_init_data(init_data, settings.TELEGRAM_BOT_TOKEN)

        try:
            tg_user = json.loads(parsed["user"])
            tg_id = tg_user["id"]
        except (KeyError, ValueError, TypeError):
            raise AuthenticationFailed("Could not read Telegram user data.")

        try:
            profile = TelegramProfile.objects.select_related('user').get(telegram_id=tg_id)
        except TelegramProfile.DoesNotExist:
            raise AuthenticationFailed("No account associated with this Telegram account.")

        user = profile.user

        if not user.is_active:
            raise AuthenticationFailed("This user account is deactivated.")

        refresh = self.get_token(user)

        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        }
