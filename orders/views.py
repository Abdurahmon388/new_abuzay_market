from decimal import Decimal
from django.db import transaction
from django.shortcuts import render, redirect
from django.contrib import messages
from store.models import ProductVariant
from .models import Order, OrderItem, PromoCode


@transaction.atomic
def checkout_view(request):
    cart = request.session.get('cart', {})
    if not cart:
        messages.warning(request, "Savatchangiz bo'sh!")
        return redirect('store:home')

    items = []
    subtotal = Decimal('0')
    for vid, data in cart.items():
        variant = ProductVariant.objects.select_related('product').filter(id=vid).first()
        if variant:
            qty = data['quantity']
            line_total = variant.price * qty
            subtotal += line_total
            items.append({'variant': variant, 'quantity': qty, 'line_total': line_total})

    if request.method == 'POST':
        if not request.POST.get('agree_rules'):
            messages.error(request, "Buyurtma berish uchun platforma qoidalariga rozilik belgisini qo'ying!")
            return render(request, 'orders/checkout.html', {'items': items, 'subtotal': subtotal})

        city = request.POST.get('city', 'Toshkent')
        promo_input = request.POST.get('promo_code', '').strip().upper()
        delivery_fee = Decimal('0') if city == 'Toshkent' else Decimal('25000')
        discount = Decimal('0')
        if promo_input:
            promo = PromoCode.objects.filter(code=promo_input, active=True).first()
            if promo:
                discount = (subtotal * Decimal(promo.discount_percent)) / Decimal('100')

        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            full_name=request.POST.get('full_name'),
            phone=request.POST.get('phone'),
            city=city,
            address=request.POST.get('address'),
            payment_method=request.POST.get('payment_method', 'card'),
            delivery_fee=delivery_fee,
            total_price=subtotal - discount + delivery_fee,
        )
        for item in items:
            v = ProductVariant.objects.select_for_update().get(id=item['variant'].id)
            OrderItem.objects.create(order=order, variant=v, price=v.price, quantity=item['quantity'])
            v.stock = max(0, v.stock - item['quantity'])
            v.save()

        request.session['cart'] = {}
        return render(request, 'orders/success.html', {'order': order})

    return render(request, 'orders/checkout.html', {'items': items, 'subtotal': subtotal})


def track_order_view(request):
    code = request.GET.get('code', '').strip().upper()
    order = Order.objects.filter(tracking_code=code).first() if code else None
    return render(request, 'orders/track.html', {'order': order, 'code': code})
