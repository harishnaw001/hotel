from rest_framework import serializers
from .models import Reservation, Folio, FolioItem

class ReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = '__all__'


class FolioItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = FolioItem
        fields = ['id', 'description', 'quantity', 'unit_price']


class FolioSerializer(serializers.ModelSerializer):
    items = FolioItemSerializer(many=True, required=False)
    total_amount = serializers.SerializerMethodField()

    class Meta:
        model = Folio
        fields = ['id', 'reservation', 'guest_name', 'created_at', 'items', 'total_amount']

    def get_total_amount(self, obj):
        return obj.total_amount()

    def create(self, validated_data):
        items_data = validated_data.pop('items', [])
        folio = Folio.objects.create(**validated_data)
        for item in items_data:
            FolioItem.objects.create(folio=folio, **item)
        return folio
