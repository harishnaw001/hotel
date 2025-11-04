from django.db import models
from django.utils import timezone

class Reservation(models.Model):
    guest_name = models.CharField(max_length=100)
    check_in = models.DateField()
    check_out = models.DateField()
    room_number = models.CharField(max_length=10)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.guest_name} - Room {self.room_number}"


class Folio(models.Model):
    reservation = models.ForeignKey(Reservation, on_delete=models.CASCADE, related_name='folios', null=True, blank=True)
    guest_name = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    def total_amount(self):
        return sum(item.total() for item in self.items.all())

    def __str__(self):
        return f"Folio {self.id}"


class FolioItem(models.Model):
    folio = models.ForeignKey(Folio, on_delete=models.CASCADE, related_name='items')
    description = models.CharField(max_length=255)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    def total(self):
        return self.quantity * self.unit_price

    def __str__(self):
        return f"{self.description} ({self.quantity}x)"
