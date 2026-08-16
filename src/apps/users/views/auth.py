# src/apps/analytics/views.py
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.permissions import AllowAny
from src.apps.users.serializers import TelegramTokenObtainSerializer


class TelegramLoginView(TokenObtainPairView):
    permission_classes = (AllowAny,)
    serializer_class = TelegramTokenObtainSerializer