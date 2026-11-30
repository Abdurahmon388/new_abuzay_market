from django.db.models import Q
from rest_framework import viewsets, filters, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    lookup_field = "slug"


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related("category").prefetch_related("variants").all()
    serializer_class = ProductSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name", "name_ru", "name_en", "brand", "description", "category__name"]
    ordering_fields = ["base_price", "created_at", "views_count"]

    def get_queryset(self):
        qs = super().get_queryset()
        category_slug = self.request.query_params.get("category")
        min_price = self.request.query_params.get("min_price")
        max_price = self.request.query_params.get("max_price")
        featured = self.request.query_params.get("featured")

        if category_slug:
            qs = qs.filter(category__slug=category_slug)
        if min_price:
            qs = qs.filter(base_price__gte=min_price)
        if max_price:
            qs = qs.filter(base_price__lte=max_price)
        if featured == "true":
            qs = qs.filter(is_featured=True)
        return qs


@api_view(["POST"])
@permission_classes([AllowAny])
def ai_support_chat(request):
    user_msg = request.data.get("message", "").strip()
    if not user_msg:
        return Response({"error": "Xabar bo'sh bo'lishi mumkin emas"}, status=status.HTTP_400_BAD_REQUEST)

    lower_msg = user_msg.lower()

    if any(k in lower_msg for k in ["nasiya", "muddatli", "bo'lib", "ssuda", "рассрочка"]):
        reply = (
            "Abuzay Marketda barcha mahsulotlarni <b>0% boshlang'ich to'lov</b> bilan 12 oygacha "
            "halol muddatli to'lovga (Uzcard/Humo kartasi orqali 2 daqiqada) xarid qilishingiz mumkin."
        )
    elif any(k in lower_msg for k in ["yetkazib", "dostavka", "доставка"]):
        reply = (
            "Toshkent shahri bo'ylab 24 soat ichida <b>BEPUL</b> yetkazib beramiz. "
            "Viloyatlarga 1-3 ish kunida yetib boradi."
        )
    else:
        keywords = [w for w in lower_msg.split() if len(w) > 2]
        query = Q()
        for kw in keywords:
            query |= Q(name__icontains=kw) | Q(brand__icontains=kw) | Q(category__name__icontains=kw)

        matched = Product.objects.filter(query)[:3] if keywords else Product.objects.filter(is_featured=True)[:3]
        if matched.exists():
            items_text = "<br>".join(
                [f"• <b>{p.name}</b> — {int(p.base_price):,} so'm (oyiga {int(p.monthly_installment):,} so'm)" for p in matched]
            )
            reply = f"Sizga mos keladigan eng yaxshi mahsulotlar:<br>{items_text}"
        else:
            reply = "Savolingiz qabul qilindi! Katalogdan kerakli bo'limni tanlang yoki mahsulot nomini yozing."

    return Response({"reply": reply})