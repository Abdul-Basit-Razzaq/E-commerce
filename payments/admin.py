from django.contrib import admin

from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
	list_display = ("id", "order", "amount", "provider", "status", "processed_at")
	list_filter = ("provider", "status", "processed_at")
	search_fields = ("order__id", "external_reference")
	readonly_fields = ("processed_at", "completed_at")
	
	fieldsets = (
		(None, {"fields": ("order", "amount", "provider")}),
		("Status & Reference", {"fields": ("status", "external_reference")}),
		("Timeline", {"fields": ("processed_at", "completed_at", "collected_at")}),
		("Notes", {"fields": ("notes",)}),
	)
	
	def save_model(self, request, obj, form, change):
		"""Log admin changes"""
		if change and 'status' in form.changed_data:
			obj.notes += f"\n[{request.user.email}] Changed status to {obj.status}"
		super().save_model(request, obj, form, change)
