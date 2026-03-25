from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone


class User(AbstractUser):
	email = models.EmailField(unique=True)
	phone_number = models.CharField(max_length=20, blank=True)
	avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
	stripe_customer_id = models.CharField(max_length=120, blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	USERNAME_FIELD = "email"
	REQUIRED_FIELDS = ["username"]

	def __str__(self):
		return self.email

	class Meta:
		verbose_name = "User"
		verbose_name_plural = "Users"


class Runner(User):
	"""
	Runner model that extends User.
	Represents delivery personnel with vehicle and service area info.
	"""
	vehicle = models.CharField(max_length=50, blank=True, help_text="e.g., Motorcycle, Car")
	service_area = models.CharField(max_length=255, blank=True, help_text="Geographic service area")
	is_active_runner = models.BooleanField(default=False, help_text="Whether runner is available for deliveries")

	class Meta:
		verbose_name = "Runner"
		verbose_name_plural = "Runners"

	def __str__(self):
		return f"Runner: {self.email}"


class UserAddress(models.Model):
	"""
	Model to store multiple addresses for a user.
	Supports checkout address selection.
	"""
	class AddressType(models.TextChoices):
		HOME = "HOME", "Home"
		OFFICE = "OFFICE", "Office"
		OTHER = "OTHER", "Other"

	user = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.CASCADE,
		related_name="addresses"
	)
	address_type = models.CharField(
		max_length=20,
		choices=AddressType.choices,
		default=AddressType.HOME
	)
	title = models.CharField(max_length=100, blank=True, help_text="e.g., My Office")
	address_line1 = models.CharField(max_length=255)
	address_line2 = models.CharField(max_length=255, blank=True)
	city = models.CharField(max_length=100)
	state = models.CharField(max_length=100)
	postal_code = models.CharField(max_length=20)
	country = models.CharField(max_length=100, default="Pakistan")
	phone_number = models.CharField(max_length=20, blank=True)
	is_default = models.BooleanField(default=False)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		unique_together = ('user', 'is_default')
		verbose_name = "User Address"
		verbose_name_plural = "User Addresses"
		ordering = ['-is_default', '-created_at']

	def __str__(self):
		return f"{self.title or self.address_type} - {self.user.email}"

	def full_address(self):
		"""Return formatted full address"""
		parts = [
			self.address_line1,
			self.address_line2,
			self.city,
			self.state,
			self.postal_code,
			self.country
		]
		return ", ".join([p for p in parts if p])


class SignupOTP(models.Model):
	class Purpose(models.TextChoices):
		SIGNUP = "SIGNUP", "Signup"

	user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="signup_otps")
	phone_number = models.CharField(max_length=20)
	code = models.CharField(max_length=6)
	purpose = models.CharField(max_length=20, choices=Purpose.choices, default=Purpose.SIGNUP)
	expires_at = models.DateTimeField()
	verified_at = models.DateTimeField(null=True, blank=True)
	attempt_count = models.PositiveSmallIntegerField(default=0)
	created_at = models.DateTimeField(auto_now_add=True)

	def is_valid_code(self, submitted: str) -> bool:
		if self.verified_at:
			return False
		if self.expires_at < timezone.now():
			return False
		return self.code == submitted

	def mark_verified(self):
		self.verified_at = timezone.now()
		self.save(update_fields=["verified_at"])

	class Meta:
		ordering = ["-created_at"]


# Signal to handle User avatar uploads to Cloudinary
@receiver(post_save, sender=User)
def handle_user_avatar_upload(sender, instance, created, **kwargs):
	"""
	Automatically handles avatar upload to Cloudinary.
	The avatar field will automatically use Cloudinary storage if configured.
	"""
	if instance.avatar and hasattr(instance.avatar, 'url'):
		# Avatar is already uploaded to Cloudinary via django-cloudinary-storage
		pass  # No additional action needed

