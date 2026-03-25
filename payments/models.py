from django.db import models


class Payment(models.Model):
	class Provider(models.TextChoices):
		CASH_ON_DELIVERY = "COD", "Cash on Delivery"
		BANK_TRANSFER = "BANK_TRANSFER", "Direct Bank Transfer"
		STRIPE = "STRIPE", "Stripe"
		RAZORPAY = "RAZORPAY", "Razorpay"
		JAZZ_CASH = "JAZZ_CASH", "JazzCash"
		EASY_PAISA = "EASY_PAISA", "EasyPaisa"

	class Status(models.TextChoices):
		PENDING = "PENDING", "Pending"
		PROCESSING = "PROCESSING", "Processing"
		COMPLETED = "COMPLETED", "Completed"
		FAILED = "FAILED", "Failed"
		CANCELLED = "CANCELLED", "Cancelled"
		REFUNDED = "REFUNDED", "Refunded"

	order = models.OneToOneField('orders.Order', on_delete=models.PROTECT, related_name="payment")
	amount = models.DecimalField(max_digits=10, decimal_places=2)
	provider = models.CharField(max_length=20, choices=Provider.choices, default=Provider.CASH_ON_DELIVERY)
	status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
	external_reference = models.CharField(max_length=200, blank=True, help_text="Transaction ID from payment gateway")
	processed_at = models.DateTimeField(auto_now_add=True, help_text="When payment record was created")
	completed_at = models.DateTimeField(null=True, blank=True, help_text="When payment was verified/completed")
	collected_at = models.DateTimeField(null=True, blank=True, help_text="When payment was actually collected (for COD)")
	notes = models.TextField(blank=True, help_text="Admin notes about this payment")

	class Meta:
		ordering = ['-processed_at']

	def __str__(self):
		return f"Payment #{self.id} - {self.order.id} ({self.status})"
	
	def mark_completed(self):
		"""Mark payment as completed"""
		from django.utils import timezone
		self.status = self.Status.COMPLETED
		self.completed_at = timezone.now()
		self.save()
	
	def mark_failed(self):
		"""Mark payment as failed"""
		self.status = self.Status.FAILED
		self.save()
	
	def refund(self):
		"""Mark payment as refunded"""
		self.status = self.Status.REFUNDED
		self.save()

