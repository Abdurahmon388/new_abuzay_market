from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Order

class PaymentWebhookAPIView(APIView):
    def post(self, request):
        order = Order.objects.filter(tracking_code=request.data.get('tracking_code', '').upper()).first()
        if order:
            order.is_paid = True
            order.status = 'paid'
            order.save()
            return Response({"status": "paid"})
        return Response({"error": "not found"}, status=404)
