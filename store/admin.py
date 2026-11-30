from django.contrib import admin
from .models import Category, Product, ProductVariant, Review, Wishlist

class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 1

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'name_ru', 'name_en', 'slug')

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'brand', 'category', 'base_price', 'total_stock')
    list_filter = ('category', 'brand')
    inlines = [ProductVariantInline]

admin.site.register(Review)
admin.site.register(Wishlist)
