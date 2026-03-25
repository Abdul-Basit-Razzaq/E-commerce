from django.conf import settings
from django.db import models
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver


class ProductCategory(models.Model):
	name = models.CharField(max_length=120, unique=True)
	slug = models.SlugField(max_length=140, unique=True)
	parent = models.ForeignKey(
		"self",
		on_delete=models.CASCADE,
		related_name="children",
		null=True,
		blank=True,
	)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		verbose_name = "Product Category"
		verbose_name_plural = "Product Categories"

	def __str__(self):
		return self.name


class Product(models.Model):
	name = models.CharField(max_length=160)
	slug = models.SlugField(max_length=180, unique=True, null=True, blank=True)
	sku = models.CharField(max_length=64, default="")
	category = models.ForeignKey(
		ProductCategory,
		on_delete=models.PROTECT,
		related_name="products",
		null=True,
		blank=True,
	)
	description = models.TextField(blank=True)
	price = models.DecimalField(max_digits=10, decimal_places=2)
	stock = models.PositiveIntegerField(default=0)
	is_active = models.BooleanField(default=True)
	image = models.ImageField(upload_to="products/", blank=True, null=True)
	image_url = models.URLField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		indexes = [models.Index(fields=["slug"]), models.Index(fields=["sku"])]

	def __str__(self):
		return self.name

	def refresh_image_url(self):
		"""Sync image_url with stored image."""
		if self.image and hasattr(self.image, "url"):
			self.image_url = self.image.url

	def save(self, *args, **kwargs):
		"""Ensure image_url tracks the stored image location."""
		is_new = self.pk is None
		super().save(*args, **kwargs)
		if self.image and hasattr(self.image, "url") and self.image_url != self.image.url:
			self.image_url = self.image.url
			Product.objects.filter(pk=self.pk).update(image_url=self.image_url)


# Signal to update image_url when image is uploaded
@receiver(post_save, sender=Product)
def update_product_image_url(sender, instance, created, **kwargs):
	"""
	Automatically update image_url when a product image is uploaded.
	This works with Cloudinary storage automatically.
	"""
	if instance.image and hasattr(instance.image, 'url'):
		new_url = instance.image.url
		if instance.image_url != new_url:
			Product.objects.filter(pk=instance.pk).update(image_url=new_url)


class Cart(models.Model):
	class Status(models.TextChoices):
		OPEN = "OPEN", "Open"
		CHECKED_OUT = "CHECKED_OUT", "Checked Out"
		ABANDONED = "ABANDONED", "Abandoned"

	user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="carts")
	status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	def __str__(self):
		return f"Cart<{self.user}:{self.status}>"


class CartItem(models.Model):
	cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
	product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="cart_items")
	quantity = models.PositiveIntegerField(default=1)
	added_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		unique_together = ("cart", "product")

	def __str__(self):
		return f"{self.product} x {self.quantity}"
