from django.contrib import admin
from .models import Order, OrderItem, PromoCode

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('tracking_code', 'full_name', 'phone', 'city', 'total_price', 'status')

admin.site.register(PromoCode)
