from django.urls import path
from . import views

app_name = 'store'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('rules/', views.rules_view, name='rules'),
    path('lang/<str:lang_code>/', views.set_language_view, name='set_lang'),
    path('api/live-search/', views.live_search_api, name='live_search'),
    path('api/support-ai/', views.support_ai_api, name='support_ai'),
    path('product/<slug:slug>/', views.product_detail_view, name='product_detail'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/qty/<int:variant_id>/<str:action>/', views.update_cart_qty, name='update_cart_qty'),
    path('cart/remove/<int:variant_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('wishlist/toggle/<int:product_id>/', views.toggle_wishlist, name='toggle_wishlist'),
]
