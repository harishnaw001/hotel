from django.urls import path
from . import views

urlpatterns = [
    path('reports/daily/', views.DailyReportView.as_view(), name='daily-report'),
    path('reports/tax-summary/', views.TaxSummaryView.as_view(), name='tax-summary'),
    path('reports/outstanding/', views.OutstandingBillsView.as_view(), name='outstanding-bills'),
]
