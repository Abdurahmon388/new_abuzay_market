import random
from datetime import timedelta
from django.utils import timezone
from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('customer', 'Xaridor'),
        ('vendor', 'Sotuvchi'),
        ('admin', 'Administrator'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer')
    phone = models.CharField(max_length=20, blank=True)
    city = models.CharField(max_length=100, default="Toshkent")
    address = models.TextField(blank=True)
    shop_name = models.CharField(max_length=120, blank=True)
    is_verified = models.BooleanField(default=False)
    is_verified_vendor = models.BooleanField(default=False)


class OTPVerification(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='otps')
    code = models.CharField(max_length=6)
    channel = models.CharField(max_length=20, default='google_email')
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    @classmethod
    def generate_for_user(cls, user, channel='google_email'):
        code = f"{random.randint(100000, 999999)}"
        return cls.objects.create(user=user, code=code, channel=channel)

    def is_valid(self):
        if self.is_used:
            return False
        return timezone.now() <= self.created_at + timedelta(minutes=10)
