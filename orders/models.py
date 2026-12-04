import secrets
from decimal import Decimal

from django.db import models

from menu.models import MenuItem


def new_reference():
    """Short random code like 'A3F9C1'. Random so people can't guess other orders."""
    while True:
        reference = secrets.token_hex(3).upper()
        if not Order.objects.filter(reference=reference).exists():
            return reference


class Order(models.Model):
    class OrderType(models.TextChoices):
        COLLECTION = "collection", "Collection"
        DELIVERY = "delivery", "Delivery"

    class Status(models.TextChoices):
        RECEIVED = "received", "Received"
        PREPARING = "preparing", "Preparing"
        READY = "ready", "Ready"
        OUT_FOR_DELIVERY = "out", "Out for delivery"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    reference = models.CharField(max_length=6, unique=True, editable=False)
    customer_name = models.CharField(max_length=80)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    order_type = models.CharField(max_length=10, choices=OrderType.choices)
    address = models.CharField(max_length=200, blank=True)
    postcode = models.CharField(max_length=10, blank=True)
    notes = models.CharField(max_length=200, blank=True)
    delivery_fee = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("0.00"))
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.RECEIVED)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order {self.reference}"

    def save(self, *args, **kwargs):
        if not self.reference:
            self.reference = new_reference()
        super().save(*args, **kwargs)

    @property
    def subtotal(self):
        return sum((line.line_total for line in self.items.all()), Decimal("0.00"))

    @property
    def total(self):
        return self.subtotal + self.delivery_fee

    def progress_steps(self):
        """The steps shown on the order page, with the ones already reached marked done."""
        last_step = (
            self.Status.OUT_FOR_DELIVERY
            if self.order_type == self.OrderType.DELIVERY
            else self.Status.READY
        )
        steps = [self.Status.RECEIVED, self.Status.PREPARING, last_step, self.Status.COMPLETED]
        if self.status == self.Status.CANCELLED:
            return []

        # "ready" and "out" are the same stage, so map either one to the third step
        current = last_step if self.status in (self.Status.READY, self.Status.OUT_FOR_DELIVERY) else self.status
        reached = steps.index(current)
        return [{"label": step.label, "done": i <= reached} for i, step in enumerate(steps)]


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    # Keep a copy of the name and price, so old orders stay correct if the menu changes
    menu_item = models.ForeignKey(MenuItem, on_delete=models.SET_NULL, null=True)
    name = models.CharField(max_length=80)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    quantity = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.quantity} x {self.name}"

    @property
    def line_total(self):
        return self.price * self.quantity
