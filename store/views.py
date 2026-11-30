from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q, Avg, F
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Category, Product, ProductVariant, Review, Wishlist
from orders.models import Order


def set_language_view(request, lang_code):
    if lang_code in ['uz', 'ru', 'en']:
        request.session['lang'] = lang_code
    return redirect(request.META.get('HTTP_REFERER', 'store:home'))


def rules_view(request):
    return render(request, 'store/rules.html')


def home_view(request):
    products = Product.objects.select_related('category', 'vendor').prefetch_related('variants', 'reviews').all()
    category_slug = request.GET.get('category')
    selected_brand = request.GET.get('brand')
    max_price = request.GET.get('max_price')
    query = request.GET.get('q')
    sort = request.GET.get('sort', 'popular')

    if category_slug:
        products = products.filter(category__slug=category_slug)
    if selected_brand:
        products = products.filter(brand__iexact=selected_brand)
    if max_price and max_price.isdigit():
        products = products.filter(base_price__lte=int(max_price))
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(name_ru__icontains=query) | Q(name_en__icontains=query) | Q(brand__icontains=query)
        )

    if sort == 'price_asc':
        products = products.order_by('base_price')
    elif sort == 'price_desc':
        products = products.order_by('-base_price')
    elif sort == 'latest':
        products = products.order_by('-created_at')
    else:
        products = products.order_by('-is_featured', '-views_count', 'base_price')

    available_brands = Product.objects.values_list('brand', flat=True).distinct().order_by('brand')

    return render(request, 'store/home.html', {
        'products': products,
        'available_brands': available_brands,
        'selected_category': category_slug,
        'selected_brand': selected_brand,
        'max_price': max_price or '',
        'sort': sort,
        'query': query or '',
    })


def live_search_api(request):
    q = request.GET.get('q', '').strip()
    if len(q) < 2:
        return JsonResponse({'results': []})
    matches = Product.objects.filter(Q(name__icontains=q) | Q(name_ru__icontains=q) | Q(name_en__icontains=q) | Q(brand__icontains=q))[:7]
    data = [
        {
            'name': p.name,
            'slug': p.slug,
            'price': f"{int(p.base_price):,}".replace(',', ' '),
            'image': p.get_image,
            'category': p.category.name,
        }
        for p in matches
    ]
    return JsonResponse({'results': data})


def support_ai_api(request):
    q = request.GET.get('q', '').strip().lower()
    lang = request.session.get('lang', 'uz')

    # Check if user typed an order tracking code like ABZ-XXXXXX
    if 'abz-' in q:
        words = q.upper().split()
        code = next((w for w in words if w.startswith('ABZ-')), '')
        order = Order.objects.filter(tracking_code=code).first()
        if order:
            if lang == 'ru':
                return JsonResponse({'reply': f"Заказ {order.tracking_code}: статус «{order.get_status_display()}», сумма {int(order.total_price):,} сум."})
            elif lang == 'en':
                return JsonResponse({'reply': f"Order {order.tracking_code}: status is '{order.get_status_display()}', total {int(order.total_price):,} UZS."})
            return JsonResponse({'reply': f"Buyurtma {order.tracking_code}: holati «{order.get_status_display()}», jami summa {int(order.total_price):,} so'm."})

    # Smart bilingual/trilingual intent matching
    if any(k in q for k in ['yetkaz', 'dostavka', 'delivery', 'kuryer', 'toshkent']):
        replies = {
            'uz': "🚚 Toshkent shahri bo'ylab buyurtmalar 1 kun ichida BEPUL yetkazib beriladi. Boshqa viloyatlarga 2–3 ish kunida yetkaziladi (25 000 so'm).",
            'ru': "🚚 Доставка по Ташкенту БЕСПЛАТНА и занимает 1 день. В регионы Узбекистана — 2–3 рабочих дня (25 000 сум).",
            'en': "🚚 Delivery across Tashkent is FREE within 1 day. Regional delivery takes 2–3 business days (25,000 UZS).",
        }
    elif any(k in q for k in ['promo', 'chegirma', 'skidka', 'discount', 'kupon']):
        replies = {
            'uz': "🎁 Rasmiylashtirish sahifasida ABUZAY10 promokodini kiriting va barcha mahsulotlarga 10% chegirmaga ega bo'ling!",
            'ru': "🎁 Введите промокод ABUZAY10 при оформлении заказа и получите скидку 10% на всю корзину!",
            'en': "🎁 Enter promo code ABUZAY10 at checkout for an instant 10% discount on your order!",
        }
    elif any(k in q for k in ['qaytar', 'vozvrat', 'return', 'kafolat', 'garantiya', 'qoida']):
        replies = {
            'uz': "🛡️ O'zbekiston iste'molchilar huquqlari qonuniga muvofiq, mahsulot o'lchami to'g'ri kelmasa 10 kun ichida almashtirish yoki pulni qaytarish kafolatlanadi.",
            'ru': "🛡️ Согласно правилам Abuzay Market, вы можете обменять или вернуть товар в течение 10 дней с сохранением товарного вида.",
            'en': "🛡️ Under Abuzay Market policy, you can exchange or return items within 10 days if unworn and in original packaging.",
        }
    elif any(k in q for k in ['tolov', "to'lov", 'oplata', 'pay', 'click', 'payme', 'humo', 'uzcard', 'nasiya']):
        replies = {
            'uz': "💳 To'lovni Humo, Uzcard, Click, Payme orqali yoki buyurtma qo'lingizga yetib borganda naqd pulda amalga oshirishingiz mumkin. 0% muddatli to'lov ham mavjud.",
            'ru': "💳 Оплата принимается через Humo, Uzcard, Click, Payme или наличными курьеру при получении. Доступна рассрочка 0%.",
            'en': "💳 We accept Humo, Uzcard, Click, Payme, or Cash on Delivery. 0% monthly installments are also available.",
        }
    elif any(k in q for k in ['telefon', 'aloqa', 'operator', 'contact', 'manzil']):
        replies = {
            'uz': "📞 Operator bilan bog'lanish: +998 93 094 09 46 (Har kuni 09:00 dan 22:00 gacha). Manzil: Toshkent sh., Uchtepa tumani.",
            'ru': "📞 Телефон поддержки: +998 93 094 09 46 (Ежедневно с 09:00 до 22:00). Адрес: г. Ташкент, Учтепинский район.",
            'en': "📞 Customer Care: +998 93 094 09 46 (Daily 09:00 – 22:00). Location: Uchtepa district, Tashkent.",
        }
    else:
        # Try finding matching products in catalog
        matched_products = Product.objects.filter(Q(name__icontains=q) | Q(name_ru__icontains=q) | Q(name_en__icontains=q) | Q(brand__icontains=q))[:2]
        if matched_products:
            items_txt = ", ".join([f"{p.name} ({int(p.base_price):,} so'm)".replace(',', ' ') for p in matched_products])
            replies = {
                'uz': f"🔍 Katalogimizda mos mahsulotlar topildi: {items_txt}. Tepada qidiruv orqali ko'rishingiz mumkin!",
                'ru': f"🔍 В каталоге найдены товары: {items_txt}. Вы можете открыть их через поиск!",
                'en': f"🔍 Found matching items in our catalog: {items_txt}. Use the search bar to view them!",
            }
        else:
            replies = {
                'uz': "Savolingiz uchun rahmat! Quyidagi mavzulardan birini tanlashingiz mumkin: Yetkazib berish, Promokod, To'lov turlari, Qaytarish qoidalari yoki buyurtma kodingizni (ABZ-...) yozing.",
                'ru': "Спасибо за вопрос! Вы можете спросить про доставку, промокод ABUZAY10, способы оплаты, возврат или ввести код заказа (ABZ-...).",
                'en': "Thank you! Ask me about delivery, promo code ABUZAY10, payment methods, return rules, or type your order code (ABZ-...).",
            }

    return JsonResponse({'reply': replies.get(lang, replies['uz'])})


def product_detail_view(request, slug):
    product = get_object_or_404(Product.objects.prefetch_related('variants'), slug=slug)
    Product.objects.filter(id=product.id).update(views_count=F('views_count') + 1)
    reviews = product.reviews.select_related('user').order_by('-created_at')
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 5.0
    related_products = Product.objects.filter(category=product.category).exclude(id=product.id)[:4]

    if request.method == 'POST' and request.user.is_authenticated:
        rating = int(request.POST.get('rating', 5))
        comment = request.POST.get('comment', '').strip()
        if comment:
            Review.objects.create(product=product, user=request.user, rating=rating, comment=comment)
            messages.success(request, "Sharhingiz muvaffaqiyatli qo'shildi!")
            return redirect('store:product_detail', slug=slug)

    return render(request, 'store/product_detail.html', {
        'product': product,
        'variants': product.variants.all(),
        'reviews': reviews,
        'avg_rating': round(avg_rating, 1),
        'related_products': related_products,
    })


def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    variant_id = request.POST.get('variant_id') or request.GET.get('variant_id')
    try:
        qty = max(1, int(request.POST.get('quantity', 1)))
    except ValueError:
        qty = 1

    variant = get_object_or_404(ProductVariant, id=variant_id, product=product) if variant_id else product.variants.first()

    if not variant or variant.stock <= 0:
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'ok': False, 'message': "Omborda qolmagan!"}, status=400)
        messages.error(request, "Omborda qolmagan!")
        return redirect(request.META.get('HTTP_REFERER', 'store:home'))

    cart = request.session.get('cart', {})
    vid = str(variant.id)
    if vid in cart:
        cart[vid]['quantity'] = min(variant.stock, cart[vid]['quantity'] + qty)
    else:
        cart[vid] = {'quantity': min(variant.stock, qty)}

    request.session['cart'] = cart
    cart_count = sum(item['quantity'] for item in cart.values())

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'ok': True,
            'cart_count': cart_count,
            'product_name': product.name,
            'variant_label': f"{variant.color} / {variant.size}",
            'qty': qty,
            'price': f"{int(variant.price):,}".replace(',', ' '),
            'image': product.get_image,
        })

    messages.success(request, f"«{product.name}» ({qty} dona) savatchaga qo'shildi!")
    return redirect(request.META.get('HTTP_REFERER', 'store:home'))


def cart_view(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total_price = 0
    for vid, item in list(cart.items()):
        variant = ProductVariant.objects.select_related('product').filter(id=vid).first()
        if variant:
            subtotal = variant.price * item['quantity']
            total_price += subtotal
            cart_items.append({
                'variant': variant,
                'product': variant.product,
                'quantity': item['quantity'],
                'subtotal': subtotal,
            })
    return render(request, 'store/cart.html', {'cart_items': cart_items, 'total_price': total_price})


def update_cart_qty(request, variant_id, action):
    cart = request.session.get('cart', {})
    vid = str(variant_id)
    if vid in cart:
        variant = ProductVariant.objects.filter(id=vid).first()
        if action == 'plus' and variant:
            cart[vid]['quantity'] = min(variant.stock, cart[vid]['quantity'] + 1)
        elif action == 'minus':
            if cart[vid]['quantity'] > 1:
                cart[vid]['quantity'] -= 1
            else:
                del cart[vid]
        request.session['cart'] = cart
    return redirect('store:cart')


def remove_from_cart(request, variant_id):
    cart = request.session.get('cart', {})
    vid = str(variant_id)
    if vid in cart:
        del cart[vid]
        request.session['cart'] = cart
    return redirect('store:cart')


@login_required
def toggle_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    wish, created = Wishlist.objects.get_or_create(user=request.user, product=product)
    if not created:
        wish.delete()
        messages.info(request, "Saralanganlardan olib tashlandi.")
    else:
        messages.success(request, "Saralanganlarga qo'shildi!")
    return redirect(request.META.get('HTTP_REFERER', 'store:home'))


@login_required
def wishlist_view(request):
    items = Wishlist.objects.filter(user=request.user).select_related('product')
    return render(request, 'store/wishlist.html', {'items': items})
