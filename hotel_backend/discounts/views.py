from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema
from billing.models import Invoice
from .models import Discount, CorporateAccount, CorporateInvoice
from .serializers import DiscountSerializer, CorporateAccountSerializer, CorporateInvoiceSerializer
from discounts.models import Discount

#Discount.objects.all()
#Discount.objects.create(name="10% Off", discount_type="percentage", value=10)

class DiscountViewSet(viewsets.ModelViewSet):
    queryset = Discount.objects.all()
    serializer_class = DiscountSerializer

    @extend_schema(description="Create a new discount rule")
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)


class CorporateAccountViewSet(viewsets.ModelViewSet):
    queryset = CorporateAccount.objects.all()
    serializer_class = CorporateAccountSerializer

    @extend_schema(description="Register a new corporate account")
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    # ✅ Get all invoices linked to this corporate
    @extend_schema(description="List all invoices under a corporate account", responses=CorporateInvoiceSerializer)
    @action(detail=True, methods=["get"], url_path="invoices")
    def list_invoices(self, request, pk=None):
        try:
            corporate = CorporateAccount.objects.get(pk=pk)
        except CorporateAccount.DoesNotExist:
            return Response({"error": "Corporate account not found"}, status=status.HTTP_404_NOT_FOUND)

        invoices = CorporateInvoice.objects.filter(corporate=corporate)
        serializer = CorporateInvoiceSerializer(invoices, many=True)
        return Response(serializer.data)
