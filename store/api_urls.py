from django.urls import path, include
from rest_framework.routers import DefaultRouter
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from .api_views import CategoryViewSet, ProductViewSet, ai_support_chat

router = DefaultRouter()
router.register(r"categories", CategoryViewSet, basename="api-categories")
router.register(r"products", ProductViewSet, basename="api-products")

urlpatterns = [
    path("", include(router.urls)),
    path("ai-support/", ai_support_chat, name="api-ai-support"),
    path("schema/", SpectacularAPIView.as_view(), name="schema"),
    path("docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
]