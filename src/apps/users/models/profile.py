from django.conf import settings
from django.db import models
from phonenumber_field.modelfields import PhoneNumberField


class TelegramProfile(models.Model):
    class UserType(models.TextChoices):
        CUSTOMER = 'customer', 'Customer'
        MODELER = 'modeller', 'Modeller'

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='telegram_profile',
    )
    phone_number = PhoneNumberField(unique=True)
    profile_type = models.CharField(
        max_length=10,
        choices=UserType.choices,
        default=UserType.CUSTOMER
    )
    telegram_id = models.BigIntegerField(unique=True)
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.phone_number}"