import json

from django.contrib.auth import get_user_model, authenticate, login, logout
from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_GET, require_http_methods
from django.utils.decorators import method_decorator
from django.views import View
from django.middleware.csrf import get_token
from django.shortcuts import get_object_or_404

from .models import SignupOTP, UserAddress
from .services import send_signup_otp

User = get_user_model()


def _json_error(message: str, status: int = 400):
	return JsonResponse({"error": message}, status=status)


def _parse_json(request):
	try:
		return json.loads(request.body or "{}")
	except json.JSONDecodeError:
		return {}


@csrf_exempt
@require_POST
def send_signup_otp_view(request):
	data = _parse_json(request)
	phone = (data.get("phone") or "").strip()
	email = (data.get("email") or "").strip().lower()
	password = data.get("password") or ""
	first_name = data.get("first_name") or ""
	last_name = data.get("last_name") or ""

	if not email or not password:
		return _json_error("email and password are required")

	# Block reuse of an active account.
	if User.objects.filter(email=email, is_active=True).exists():
		return _json_error("User already registered with this email", status=409)

	with transaction.atomic():
		user, _created = User.objects.select_for_update().get_or_create(
			email=email,
			defaults={
				"username": email,
				"phone_number": phone,
				"first_name": first_name,
				"last_name": last_name,
				"role": User.Role.CUSTOMER,
				"is_active": False,
			},
		)

		# Refresh details in case user existed but was not verified yet.
		user.username = user.username or email
		user.phone_number = phone
		user.first_name = first_name or user.first_name
		user.last_name = last_name or user.last_name
		user.role = User.Role.CUSTOMER
		user.is_active = False
		if password:
			user.set_password(password)
		else:
			user.set_unusable_password()
		user.save()

		try:
			_, expires_at = send_signup_otp(user)
		except Exception as exc:  # pragma: no cover - delivery issues
			return _json_error(str(exc), status=500)

	return JsonResponse({"message": "OTP sent", "expires_at": expires_at.isoformat()})


@csrf_exempt
@require_POST
def verify_signup_otp_view(request):
	data = _parse_json(request)
	email = (data.get("email") or "").strip().lower()
	code = (data.get("otp") or "").strip()

	if not email or not code:
		return _json_error("email and otp are required")

	try:
		user = User.objects.get(email=email)
	except User.DoesNotExist:
		return _json_error("No pending signup for this email", status=404)

	if user.is_active:
		return _json_error("User already verified", status=409)

	latest_otp = SignupOTP.objects.filter(user=user, purpose=SignupOTP.Purpose.SIGNUP).order_by("-created_at").first()
	if not latest_otp:
		return _json_error("No OTP found for this signup", status=404)

	if not latest_otp.is_valid_code(code):
		latest_otp.attempt_count = latest_otp.attempt_count + 1
		latest_otp.save(update_fields=["attempt_count"])
		return _json_error("Invalid or expired OTP", status=400)

	latest_otp.mark_verified()
	user.is_active = True
	user.save(update_fields=["is_active", "updated_at"])

	return JsonResponse({"message": "Signup verified"})


@csrf_exempt
@require_POST
def upload_avatar_view(request):
	if not request.user.is_authenticated:
		return _json_error("authentication required", status=401)

	file = request.FILES.get("file")
	if not file:
		return _json_error("file is required", status=400)

	request.user.avatar.save(file.name, file)
	request.user.save(update_fields=["avatar", "updated_at"])

	return JsonResponse({"url": request.user.avatar.url})


@csrf_exempt
@require_POST
def login_view(request):
	data = _parse_json(request)
	email = data.get("email")
	password = data.get("password")
	
	if not email or not password:
		return _json_error("Email and password required")
	
	user = authenticate(request, username=email, password=password)
	if user:
		login(request, user)
		return JsonResponse({
			"message": "Logged in",
			"user": {
				"id": user.id,
				"email": user.email,
				"name": f"{user.first_name} {user.last_name}",
				"role": user.role
			}
		})
	return _json_error("Invalid credentials", status=401)

@require_GET
def profile_view(request):
	if not request.user.is_authenticated:
		return _json_error("Not authenticated", status=401)
	
	user = request.user
	return JsonResponse({
		"id": user.id,
		"email": user.email,
		"first_name": user.first_name,
		"last_name": user.last_name,
		"phone_number": user.phone_number,
		"role": user.role,
		"avatar_url": user.avatar.url if user.avatar else None,
		"address": {
			"line1": user.address_line1,
			"line2": user.address_line2,
			"city": user.city,
			"state": user.state,
			"country": user.country,
			"postal_code": user.postal_code,
		}
	})

@csrf_exempt
def logout_view(request):
	logout(request)
	return JsonResponse({"message": "Logged out"})


# ============================================================================
# ADDRESS MANAGEMENT APIS
# ============================================================================

@method_decorator(csrf_exempt, name='dispatch')
@method_decorator(require_http_methods(["GET", "POST"]), name='dispatch')
class UserAddressListView(View):
	"""
	GET /api/addresses/ - List all user addresses
	POST /api/addresses/ - Create new address
	"""
	
	def get(self, request):
		"""Get user's addresses"""
		if not request.user.is_authenticated:
			return _json_error("Authentication required", status=401)
		
		addresses = UserAddress.objects.filter(user=request.user).values(
			'id', 'address_type', 'title', 'city', 'postal_code',
			'is_default', 'address_line1', 'address_line2',
			'state', 'country'
		)
		
		default_addr = UserAddress.objects.filter(
			user=request.user, is_default=True
		).first()
		
		return JsonResponse({
			"addresses": list(addresses),
			"default_address_id": default_addr.id if default_addr else None,
			"count": len(list(addresses))
		})
	
	def post(self, request):
		"""Create new address"""
		if not request.user.is_authenticated:
			return _json_error("Authentication required", status=401)
		
		data = _parse_json(request)
		
		# Validate required fields
		required = ['address_line1', 'city', 'state', 'postal_code']
		for field in required:
			if not data.get(field):
				return _json_error(f"'{field}' is required", status=400)
		
		try:
			# If this is being set as default, unset other defaults
			if data.get('is_default', False):
				UserAddress.objects.filter(user=request.user, is_default=True).update(is_default=False)
			
			address = UserAddress.objects.create(
				user=request.user,
				address_type=data.get('address_type', UserAddress.AddressType.HOME),
				title=data.get('title', ''),
				address_line1=data['address_line1'],
				address_line2=data.get('address_line2', ''),
				city=data['city'],
				state=data['state'],
				postal_code=data['postal_code'],
				country=data.get('country', 'Pakistan'),
				is_default=data.get('is_default', False),
			)
			
			return JsonResponse({
				"success": True,
				"message": "Address created successfully",
				"address": {
					"id": address.id,
					"address_type": address.address_type,
					"title": address.title,
					"full_address": address.full_address(),
					"is_default": address.is_default,
				}
			}, status=201)
		
		except Exception as e:
			return _json_error(str(e), status=400)


@method_decorator(csrf_exempt, name='dispatch')
@method_decorator(require_http_methods(["GET", "PUT", "DELETE"]), name='dispatch')
class UserAddressDetailView(View):
	"""
	GET /api/addresses/<id>/ - Get specific address
	PUT /api/addresses/<id>/ - Update address
	DELETE /api/addresses/<id>/ - Delete address
	"""
	
	def get(self, request, address_id):
		"""Get specific address"""
		if not request.user.is_authenticated:
			return _json_error("Authentication required", status=401)
		
		address = get_object_or_404(UserAddress, id=address_id, user=request.user)
		return JsonResponse({
			"id": address.id,
			"address_type": address.address_type,
			"title": address.title,
			"address_line1": address.address_line1,
			"address_line2": address.address_line2,
			"city": address.city,
			"state": address.state,
			"postal_code": address.postal_code,
			"country": address.country,
			"is_default": address.is_default,
			"full_address": address.full_address(),
		})
	
	def put(self, request, address_id):
		"""Update address"""
		if not request.user.is_authenticated:
			return _json_error("Authentication required", status=401)
		
		address = get_object_or_404(UserAddress, id=address_id, user=request.user)
		data = _parse_json(request)
		
		try:
			# Update fields
			if 'address_type' in data:
				address.address_type = data['address_type']
			if 'title' in data:
				address.title = data['title']
			if 'address_line1' in data:
				address.address_line1 = data['address_line1']
			if 'address_line2' in data:
				address.address_line2 = data['address_line2']
			if 'city' in data:
				address.city = data['city']
			if 'state' in data:
				address.state = data['state']
			if 'postal_code' in data:
				address.postal_code = data['postal_code']
			if 'country' in data:
				address.country = data['country']
			if 'is_default' in data:
				if data['is_default']:
					UserAddress.objects.filter(user=request.user, is_default=True).exclude(pk=address.pk).update(is_default=False)
				address.is_default = data['is_default']
			
			address.save()
			
			return JsonResponse({
				"success": True,
				"message": "Address updated successfully",
				"address": {
					"id": address.id,
					"full_address": address.full_address(),
					"is_default": address.is_default,
				}
			})
		
		except Exception as e:
			return _json_error(str(e), status=400)
	
	def delete(self, request, address_id):
		"""Delete address"""
		if not request.user.is_authenticated:
			return _json_error("Authentication required", status=401)
		
		address = get_object_or_404(UserAddress, id=address_id, user=request.user)
		
		# Don't delete if it's the only address
		if request.user.addresses.count() <= 1:
			return _json_error("Cannot delete the only address", status=400)
		
		address.delete()
		return JsonResponse({"success": True, "message": "Address deleted successfully"})
