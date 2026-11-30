from django.urls import path
from .api_views import PaymentWebhookAPIView
urlpatterns = [path('payment-webhook/', PaymentWebhookAPIView.as_view())]
