from django.contrib import admin

from .models import Order, OrderItem, PickupAssignment


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
	list_display = ("id", "user", "status", "total", "placed_at")
	list_filter = ("status",)
	search_fields = ("user__email", "id")


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
	list_display = ("order", "product", "quantity", "line_total")
	search_fields = ("product__name", "order__id")


@admin.register(PickupAssignment)
class PickupAssignmentAdmin(admin.ModelAdmin):
	list_display = ("order", "runner", "status", "assigned_at")
	list_filter = ("status",)
	search_fields = ("order__id", "runner__email")
