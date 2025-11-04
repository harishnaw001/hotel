from django.db import models
from billing.models import Invoice

class Payment(models.Model):
    invoice = models.ForeignKey(Invoice, related_name="payments", on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=50, default="paypal")  # Change default if needed
    
    # New fields for PayPal integration
    paypal_payment_id = models.CharField(max_length=255, blank=True, null=True, unique=True)
    
    status = models.CharField(
        max_length=20, 
        default="created",
        choices=[('created', 'Created'), ('completed', 'Completed'), ('failed', 'Failed'), ('refunded', 'Refunded')]
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment #{self.id} - Invoice #{self.invoice.id}"