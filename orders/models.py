import uuid
from django.db import models
from django.conf import settings
from store.models import ProductVariant


class PromoCode(models.Model):
    code = models.CharField(max_length=30, unique=True)
    discount_percent = models.PositiveSmallIntegerField(default=10)
    active = models.BooleanField(default=True)


class Order(models.Model):
    PAYMENT_CHOICES = [
        ('card', 'Bank kartasi (Humo / Uzcard)'),
        ('click', 'Click'),
        ('payme', 'Payme'),
        ('cash', 'Naqd pul (Yetkazib berilganda)'),
    ]
    STATUS_CHOICES = [
        ('new', 'Yangi'),
        ('paid', "To'langan"),
        ('shipping', 'Kuryerda'),
        ('delivered', 'Yetkazildi'),
    ]

    tracking_code = models.CharField(max_length=16, unique=True, blank=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=25)
    city = models.CharField(max_length=100, default="Toshkent")
    address = models.TextField()
    payment_method = models.CharField(max_length=20, choices=PAYMENT_CHOICES, default='card')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    is_paid = models.BooleanField(default=False)
    delivery_fee = models.DecimalField(max_digits=10, decimal_places=0, default=0)
    total_price = models.DecimalField(max_digits=12, decimal_places=0, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.tracking_code:
            self.tracking_code = f"ABZ-{uuid.uuid4().hex[:6].upper()}"
        super().save(*args, **kwargs)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    variant = models.ForeignKey(ProductVariant, on_delete=models.SET_NULL, null=True)
    price = models.DecimalField(max_digits=12, decimal_places=0)
    quantity = models.PositiveIntegerField(default=1)
