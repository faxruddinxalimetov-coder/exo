from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView, TokenRefreshView,
    TokenVerifyView, TokenBlacklistView
)
from src.apps.users.views import TelegramLoginView


urlpatterns = [
    path('token/verify/', TokenVerifyView.as_view(), name='verify'),
    path('token/login/', TokenObtainPairView.as_view(), name='login'),
    path('token/logout/', TokenBlacklistView.as_view(), name='logout'),
    path('token/refresh/', TokenRefreshView.as_view(), name='refresh'),
    path('telegram/login/', TelegramLoginView.as_view(), name='tg_login'), 
]