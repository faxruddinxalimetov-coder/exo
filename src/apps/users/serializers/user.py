# serializers.py
from rest_framework import serializers
from django.contrib.auth import get_user_model
from src.apps.users.models import TelegramProfile

User = get_user_model()


class TelegramProfileNestedSerializer(serializers.ModelSerializer):
    class Meta:
        model = TelegramProfile
        fields = ('telegram_id', 'username', 'profile_type', 'is_verified')


class MeSerializer(serializers.ModelSerializer):
    telegram = TelegramProfileNestedSerializer(source='telegramprofile', read_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'is_active', 'date_joined', 'telegram')