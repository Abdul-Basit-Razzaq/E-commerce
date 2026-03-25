from django.conf import settings
from django.db import models


class Order(models.Model):
	class Status(models.TextChoices):
		PENDING = "PENDING", "Pending"
		CONFIRMED = "CONFIRMED", "Confirmed"
		PAYMENT_PENDING = "PAYMENT_PENDING", "Payment Pending"
		PAID = "PAID", "Paid"
		ASSIGNED = "ASSIGNED", "Assigned to Runner"
		OUT_FOR_DELIVERY = "OUT_FOR_DELIVERY", "Out for Delivery"
		DELIVERED = "DELIVERED", "Delivered"
		CANCELLED = "CANCELLED", "Cancelled"

	class PaymentMethod(models.TextChoices):
		CASH_ON_DELIVERY = "COD", "Cash on Delivery"
		BANK_TRANSFER = "BANK_TRANSFER", "Direct Bank Transfer"
		STRIPE = "STRIPE", "Stripe"
		RAZORPAY = "RAZORPAY", "Razorpay"

	user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="orders")
	cart = models.OneToOneField('carts.Cart', on_delete=models.PROTECT, related_name="order", null=True, blank=True)
	status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
	payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices, default=PaymentMethod.CASH_ON_DELIVERY)
	subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	tax = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	shipping_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	shipping_address = models.TextField(blank=True)
	placed_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ['-placed_at']

	def __str__(self):
		return f"Order#{self.id}"


class OrderItem(models.Model):
	order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
	product = models.ForeignKey('carts.Product', on_delete=models.PROTECT, related_name="order_items")
	quantity = models.PositiveIntegerField(default=1)
	unit_price = models.DecimalField(max_digits=10, decimal_places=2)
	line_total = models.DecimalField(max_digits=10, decimal_places=2)

	def __str__(self):
		return f"{self.product} x {self.quantity}"


class PickupAssignment(models.Model):
	class Status(models.TextChoices):
		ASSIGNED = "ASSIGNED", "Assigned"
		PICKED_UP = "PICKED_UP", "Picked Up"
		DELIVERED = "DELIVERED", "Delivered"
		CANCELLED = "CANCELLED", "Cancelled"

	order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="pickup_assignment")
	runner = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.PROTECT,
		related_name="assigned_deliveries",
		limit_choices_to={"role": "RUNNER"},
	)
	status = models.CharField(max_length=20, choices=Status.choices, default=Status.ASSIGNED)
	assigned_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	def __str__(self):
		return f"Pickup<{self.order_id}:{self.status}>"
