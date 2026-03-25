from django.contrib import admin
from django.utils.html import mark_safe

from .models import Cart, CartItem, Product, ProductCategory


@admin.register(ProductCategory)
class ProductCategoryAdmin(admin.ModelAdmin):
	prepopulated_fields = {"slug": ("name",)}
	list_display = ("name", "parent", "created_at")
	search_fields = ("name",)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
	exclude = ("image_url",)
	prepopulated_fields = {"slug": ("name",)}
	list_display = ("name", "sku", "category", "price", "stock", "is_active", "image_preview")
	search_fields = ("name", "sku")
	list_filter = ("is_active", "category")

	def image_preview(self, obj):
		if obj.image:
			return mark_safe(f'<img src="{obj.image.url}" style="height: 50px;"/>')
		return ""
	image_preview.short_description = "Image Preview"


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
	list_display = ("user", "status", "created_at")
	list_filter = ("status",)
	search_fields = ("user__email",)


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
	list_display = ("cart", "product", "quantity", "added_at")
	search_fields = ("product__name", "cart__user__email")
