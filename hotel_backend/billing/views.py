from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Invoice, InvoiceItem, CreditNote, DebitNote
from .serializers import InvoiceSerializer, InvoiceItemSerializer, CreditNoteSerializer, DebitNoteSerializer
from folio.models import Folio
from django.http import HttpResponse
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4


class InvoiceViewSet(viewsets.ModelViewSet):
    queryset = Invoice.objects.all()
    serializer_class = InvoiceSerializer
    permission_classes = [IsAuthenticated]

    # POST /api/invoices – Generate new invoice from folio
    def create(self, request, *args, **kwargs):
        folio_data = request.data.get('folio')
        if isinstance(folio_data, dict):
            folio_id = folio_data.get('id')
        else:
            folio_id = folio_data

        try:
            folio = Folio.objects.get(id=folio_id)
        except Folio.DoesNotExist:
            return Response({"error": "Folio not found"}, status=status.HTTP_404_NOT_FOUND)

        invoice = Invoice.objects.create(folio=folio, total_amount=0)
        for item in folio.items.all():
            InvoiceItem.objects.create(
                invoice=invoice,
                description=item.description,
                amount=float(item.quantity) * float(item.unit_price)
            )
            invoice.total_amount += float(item.quantity) * float(item.unit_price)
        invoice.save()

        serializer = InvoiceSerializer(invoice)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    # GET /api/invoices/{id} – Retrieve invoice details
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    # GET /api/invoices/{id}/pdf – Download invoice as PDF
    @action(detail=True, methods=['get'])
    def pdf(self, request, pk=None):
        invoice = self.get_object()
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="invoice_{invoice.id}.pdf"'

        # Create PDF
        p = canvas.Canvas(response, pagesize=A4)
        width, height = A4

        p.setFont("Helvetica-Bold", 20)
        p.drawString(50, height - 50, f"Invoice #{invoice.id}")

        p.setFont("Helvetica", 14)
        p.drawString(50, height - 100, f"Folio ID: {invoice.folio.id}")
        p.drawString(50, height - 130, f"Total Amount: {invoice.total_amount:.2f}")

        # List invoice items
        y = height - 180
        p.setFont("Helvetica", 12)
        for item in invoice.items.all():
            p.drawString(50, y, f"{item.description} - {item.amount:.2f}")
            y -= 20

        p.showPage()
        p.save()

        return response

    # POST /api/invoices/{id}/credit-note – Create credit note for refund
    @action(detail=True, methods=['post'])
    def credit_note(self, request, pk=None):
        invoice = self.get_object()
        serializer = CreditNoteSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(invoice=invoice)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # POST /api/invoices/{id}/debit-note – Add extra charge (debit note)
    @action(detail=True, methods=['post'])
    def debit_note(self, request, pk=None):
        invoice = self.get_object()
        serializer = DebitNoteSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(invoice=invoice)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
