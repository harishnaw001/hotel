from rest_framework import serializers
from .models import Discount, CorporateAccount, CorporateInvoice
from billing.serializers import InvoiceSerializer

class DiscountSerializer(serializers.ModelSerializer):
    class Meta:
        model = Discount
        fields = ['id', 'name', 'discount_type', 'value', 'active']

class CorporateAccountSerializer(serializers.ModelSerializer):
    # Use PrimaryKeyRelatedField for the ForeignKey
    discount = serializers.PrimaryKeyRelatedField(
        queryset=Discount.objects.all(),
        required=False,
        allow_null=True
    )

    class Meta:
        model = CorporateAccount
        fields = ['id', 'name', 'contact_person', 'email', 'phone', 'discount', 'created_at']

class CorporateInvoiceSerializer(serializers.ModelSerializer):
    invoice = InvoiceSerializer(read_only=True)

    class Meta:
        model = CorporateInvoice
        fields = ['id', 'corporate', 'invoice', 'created_at']
