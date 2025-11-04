from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Reservation, Folio, FolioItem
from .serializers import ReservationSerializer, FolioSerializer, FolioItemSerializer

class ReservationViewSet(viewsets.ModelViewSet):
    queryset = Reservation.objects.all().order_by('-created_at')
    serializer_class = ReservationSerializer
    permission_classes = [IsAuthenticated]


class FolioViewSet(viewsets.ModelViewSet):
    queryset = Folio.objects.all().order_by('-created_at')
    serializer_class = FolioSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=['post'])
    def items(self, request, pk=None):
        folio = self.get_object()
        serializer = FolioItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(folio=folio)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['put'], url_path='items/(?P<item_id>[^/.]+)')
    def edit_item(self, request, pk=None, item_id=None):
        folio = self.get_object()
        try:
            item = folio.items.get(id=item_id)
        except FolioItem.DoesNotExist:
            return Response({'detail': 'Item not found'}, status=404)
        serializer = FolioItemSerializer(item, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
