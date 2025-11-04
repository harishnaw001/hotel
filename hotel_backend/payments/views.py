import paypalrestsdk
from django.conf import settings
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from drf_spectacular.utils import extend_schema
from .models import Payment
from .serializers import PaymentSerializer, PaymentCreateSerializer
from billing.models import Invoice

paypalrestsdk.configure({
    "mode": settings.PAYPAL_MODE,
    "client_id": settings.PAYPAL_CLIENT_ID,
    "client_secret": settings.PAYPAL_CLIENT_SECRET,
})

class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer

    def get_serializer_class(self):
        if self.action == 'create':
            return PaymentCreateSerializer
        return PaymentSerializer

    @extend_schema(
        summary="Create a PayPal payment for an invoice",
        request=PaymentCreateSerializer,
        responses={201: PaymentSerializer}
    )
    def create(self, request, *args, **kwargs):
        serializer = PaymentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        invoice_id = serializer.validated_data.get('invoice_id')
        amount = serializer.validated_data.get('amount')
        payment_method = serializer.validated_data.get('payment_mode')

        # Verify invoice exists
        try:
            invoice = Invoice.objects.get(id=invoice_id)
        except Invoice.DoesNotExist:
            return Response(
                {"error": f"Invoice with ID {invoice_id} not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        # Create PayPal payment object
        payment = paypalrestsdk.Payment({
            "intent": "sale",
            "payer": {
                "payment_method": "paypal"
            },
            "transactions": [{
                "amount": {
                    "total": f"{amount:.2f}",
                    "currency": "USD"
                },
                "description": f"Payment for Invoice #{invoice_id}"
            }],
            "redirect_urls": {
                "return_url": request.build_absolute_uri(f"/payments/execute/"),
                "cancel_url": request.build_absolute_uri(f"/payments/cancel/"),
            }
        })

        if payment.create():
            # Save Payment model instance with PayPal payment ID
            new_payment = Payment.objects.create(
                invoice=invoice,
                amount=amount,
                payment_method=payment_method,
                paypal_payment_id=payment.id,
                status="created"
            )
            # Extract approval URL for redirect
            for link in payment.links:
                if link.rel == "approval_url":
                    approval_url = str(link.href)
                    break
            else:
                approval_url = None

            return Response({
                "payment": PaymentSerializer(new_payment).data,
                "approval_url": approval_url
            }, status=status.HTTP_201_CREATED)

        else:
            return Response(
                {"error": "Error creating PayPal payment", "details": payment.error},
                status=status.HTTP_400_BAD_REQUEST
            )

    @extend_schema(
        summary="Execute an approved PayPal payment",
        responses={200: PaymentSerializer}
    )
    @action(detail=False, methods=['get'], url_path='execute')
    def execute_payment(self, request):
        payment_id = request.query_params.get('paymentId')
        payer_id = request.query_params.get('PayerID')

        if not payment_id or not payer_id:
            return Response({"error": "Missing paymentId or PayerID"}, status=status.HTTP_400_BAD_REQUEST)

        payment = paypalrestsdk.Payment.find(payment_id)

        if payment.execute({"payer_id": payer_id}):
            try:
                # Update our Payment record to completed
                db_payment = Payment.objects.get(paypal_payment_id=payment_id)
                db_payment.status = "completed"
                db_payment.save()
            except Payment.DoesNotExist:
                return Response({"warning": "Payment not found in database; executed on PayPal"}, status=status.HTTP_200_OK)

            return Response({"message": "Payment executed successfully!"}, status=status.HTTP_200_OK)
        else:
            return Response({"error": "Payment execution failed", "details": payment.error}, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(
        summary="Cancel a PayPal payment",
    )
    @action(detail=False, methods=['get'], url_path='cancel')
    def cancel_payment(self, request):
        return Response({"message": "Payment cancelled by user"}, status=status.HTTP_200_OK)

    @extend_schema(
        summary="Get all payments for a specific invoice",
        responses={200: PaymentSerializer(many=True)}
    )
    @action(detail=False, methods=['get'], url_path='by-invoice/(?P<invoice_id>[^/.]+)')
    def get_payments_by_invoice(self, request, invoice_id=None):
        payments = Payment.objects.filter(invoice_id=invoice_id)
        serializer = PaymentSerializer(payments, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)