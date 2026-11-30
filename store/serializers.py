from rest_framework import serializers
from .models import Category, Product, ProductVariant


class CategorySerializer(serializers.ModelSerializer):
    products_count = serializers.IntegerField(source="products.count", read_only=True)

    class Meta:
        model = Category
        fields = ["id", "name", "name_ru", "name_en", "icon", "slug", "products_count"]


class ProductVariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductVariant
        fields = ["id", "sku", "color", "color_hex", "size", "price", "stock"]


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    discount_percent = serializers.IntegerField(read_only=True)
    total_stock = serializers.IntegerField(read_only=True)
    image_display = serializers.CharField(source="get_image", read_only=True)
    variants = ProductVariantSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "brand",
            "name",
            "name_ru",
            "name_en",
            "slug",
            "category",
            "category_name",
            "base_price",
            "old_price",
            "discount_percent",
            "monthly_installment",
            "total_stock",
            "material_info",
            "image_display",
            "is_featured",
            "views_count",
            "variants",
        ]