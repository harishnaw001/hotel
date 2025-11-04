from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from billing.models import Invoice
from django.db.models import Sum

class DailyReportView(APIView):
    def get(self, request):
        # Example: Summarize total revenue for today
        from django.utils import timezone
        today = timezone.now().date()
        invoices = Invoice.objects.filter(created_at__date=today)
        total_revenue = invoices.aggregate(Sum('total_amount'))['total_amount__sum'] or 0
        return Response({"date": today, "total_revenue": total_revenue}, status=status.HTTP_200_OK)


class TaxSummaryView(APIView):
    def get(self, request):
        # Example: Group by tax rates
        from django.db.models import F
        invoices = Invoice.objects.all()
        tax_summary = invoices.values('tax_rate').annotate(total_tax=Sum(F('total_amount')*F('tax_rate')/100))
        return Response(tax_summary, status=status.HTTP_200_OK)


class OutstandingBillsView(APIView):
    def get(self, request):
        # Example: Filter unpaid invoices
        unpaid_invoices = Invoice.objects.filter(status='unpaid')
        data = [{"id": inv.id, "guest_name": inv.guest_name, "total_amount": inv.total_amount} for inv in unpaid_invoices]
        return Response(data, status=status.HTTP_200_OK)
