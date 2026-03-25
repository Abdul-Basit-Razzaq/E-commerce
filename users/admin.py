from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import mark_safe

from .models import User, UserAddress, Runner


@admin.register(User)
class UserAdmin(BaseUserAdmin):
	list_display = (
		"email",
		"username",
		"avatar_preview",
		"is_active",
		"is_staff",
		"created_at",
	)
	list_filter = ("is_staff", "is_active")
	search_fields = ("email", "username", "phone_number")
	ordering = ("email",)

	fieldsets = (
		(None, {"fields": ("email", "password")}),
		("Personal info", {"fields": ("username", "phone_number", "avatar")}),
		(
			"Permissions",
			{"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")},
		),
		("Important dates", {"fields": ("last_login", "date_joined")}),
	)

	add_fieldsets = (
		(
			None,
			{
				"classes": ("wide",),
				"fields": ("email", "password1", "password2", "username"),
			},
		),
	)

	def avatar_preview(self, obj):
		"""Display avatar preview in admin list"""
		if obj.avatar:
			return mark_safe(f'<img src="{obj.avatar.url}" style="height: 40px; width: 40px; border-radius: 50%; object-fit: cover;"/>')
		return "No avatar"
	avatar_preview.short_description = "Avatar"


@admin.register(Runner)
class RunnerAdmin(BaseUserAdmin):
	list_display = (
		"email",
		"username",
		"vehicle",
		"service_area",
		"is_active_runner",
		"avatar_preview",
		"created_at",
	)
	list_filter = ("is_active_runner", "is_active", "created_at")
	search_fields = ("email", "username", "phone_number", "service_area")
	ordering = ("email",)

	fieldsets = (
		(None, {"fields": ("email", "password")}),
		("Personal info", {"fields": ("username", "phone_number", "avatar")}),
		(
			"Runner Details",
			{"fields": ("vehicle", "service_area", "is_active_runner")},
		),
		(
			"Permissions",
			{"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")},
		),
		("Important dates", {"fields": ("last_login", "date_joined")}),
	)

	add_fieldsets = (
		(
			None,
			{
				"classes": ("wide",),
				"fields": ("email", "password1", "password2", "username", "vehicle", "service_area"),
			},
		),
	)

	def avatar_preview(self, obj):
		"""Display avatar preview in admin list"""
		if obj.avatar:
			return mark_safe(f'<img src="{obj.avatar.url}" style="height: 40px; width: 40px; border-radius: 50%; object-fit: cover;"/>')
		return "No avatar"
	avatar_preview.short_description = "Avatar"


@admin.register(UserAddress)
class UserAddressAdmin(admin.ModelAdmin):
	list_display = ("user", "address_type", "title", "city", "is_default", "created_at")
	list_filter = ("address_type", "is_default", "country")
	search_fields = ("user__email", "city", "address_line1")
	readonly_fields = ("created_at", "updated_at")
	
	fieldsets = (
		(None, {"fields": ("user", "address_type", "title")}),
		("Address Details", {
			"fields": (
				"address_line1",
				"address_line2",
				"city",
				"state",
				"postal_code",
				"country",
			)
		}),
		("Settings", {"fields": ("is_default",)}),
		("Timestamps", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
	)
	
	def save_model(self, request, obj, form, change):
		"""Handle default address logic"""
		if obj.is_default:
			# Unset other default addresses for this user
			UserAddress.objects.filter(user=obj.user, is_default=True).exclude(pk=obj.pk).update(is_default=False)
		super().save_model(request, obj, form, change)


