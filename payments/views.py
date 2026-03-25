"""
Payment APIs for handling orders and payment processing
"""

import json
from decimal import Decimal
from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.db import transaction
from django.shortcuts import get_object_or_404

from orders.models import Order
from payments.models import Payment
from payments.gateway import PaymentProcessor, PaymentGatewayFactory, PaymentMethod
from carts.models import Cart


def _json_response(data, status=200):
	return JsonResponse(data, status=status)


def _json_error(message: str, status: int = 400):
	return JsonResponse({"error": message}, status=status)


def _parse_json(request):
	try:
		return json.loads(request.body or "{}")
	except:
		return {}


@method_decorator(csrf_exempt, name='dispatch')
@method_decorator(require_http_methods(["GET", "POST"]), name='dispatch')
class InitiatePaymentView(View):
	"""
	GET /api/payments/methods/ - Get available payment methods
	POST /api/payments/initiate/ - Initiate payment for an order
	"""
	
	def get(self, request):
		"""Get available payment methods"""
		methods = PaymentGatewayFactory.get_available_gateways()
		return _json_response({
			"payment_methods": methods
		})
	
	def post(self, request):
		"""Initiate payment for an order"""
		if not request.user.is_authenticated:
			return _json_error("Authentication required", status=401)
		
		data = _parse_json(request)
		order_id = data.get('order_id')
		payment_method = data.get('payment_method', PaymentMethod.CASH_ON_DELIVERY.value)
		
		if not order_id:
			return _json_error("'order_id' is required", status=400)
		
		try:
			# Get the order
			order = get_object_or_404(Order, id=order_id, user=request.user)
			
			# Check if payment already exists
			if hasattr(order, 'payment'):
				return _json_error("Payment already initiated for this order", status=400)
			
			# Validate payment method
			if payment_method not in PaymentGatewayFactory.get_available_gateways():
				return _json_error("Invalid payment method", status=400)
			
			# Initialize payment processor
			processor = PaymentProcessor(payment_method)
			
			# Initiate payment
			result = processor.initiate(order_id, order.total)
			
			with transaction.atomic():
				# Create payment record
				payment = Payment.objects.create(
					order=order,
					amount=order.total,
					provider=payment_method,
					status=Payment.Status.PENDING,
					external_reference=result.get('transaction_id', ''),
				)
				
				# Update order payment method
				order.payment_method = payment_method
				order.save(update_fields=['payment_method'])
			
			response_data = {
				"success": True,
				"payment_id": payment.id,
				"order_id": order.id,
				"amount": str(order.total),
				"method": payment_method,
				"status": result.get('status'),
				"message": result.get('message'),
			}
			
			# Add gateway-specific data if present
			if 'bank_details' in result:
				response_data['bank_details'] = result['bank_details']
			if 'reference' in result:
				response_data['reference'] = result['reference']
			
			return _json_response(response_data, status=201)
		
		except Order.DoesNotExist:
			return _json_error("Order not found", status=404)
		except Exception as e:
			return _json_error(str(e), status=400)


@method_decorator(csrf_exempt, name='dispatch')
@method_decorator(require_http_methods(["GET", "POST"]), name='dispatch')
class VerifyPaymentView(View):
	"""
	GET /api/payments/<payment_id>/status/ - Check payment status
	POST /api/payments/<payment_id>/verify/ - Verify payment (Admin only)
	"""
	
	def get(self, request, payment_id):
		"""Check payment status"""
		if not request.user.is_authenticated:
			return _json_error("Authentication required", status=401)
		
		payment = get_object_or_404(Payment, id=payment_id)
		
		# Check user access
		if payment.order.user != request.user and not request.user.is_staff:
			return _json_error("Access denied", status=403)
		
		return _json_response({
			"payment_id": payment.id,
			"order_id": payment.order.id,
			"amount": str(payment.amount),
			"method": payment.provider,
			"status": payment.status,
			"created_at": payment.processed_at.isoformat(),
			"completed_at": payment.completed_at.isoformat() if payment.completed_at else None,
		})
	
	def post(self, request, payment_id):
		"""Verify payment (Admin only)"""
		if not request.user.is_authenticated:
			return _json_error("Authentication required", status=401)
		
		if not request.user.is_staff:
			return _json_error("Admin access required", status=403)
		
		payment = get_object_or_404(Payment, id=payment_id)
		data = _parse_json(request)
		
		try:
			with transaction.atomic():
				# Mark payment as completed
				payment.mark_completed()
				
				# Update order status
				order = payment.order
				order.status = Order.Status.CONFIRMED
				order.save(update_fields=['status', 'updated_at'])
				
				return _json_response({
					"success": True,
					"message": "Payment verified and order confirmed",
					"payment_id": payment.id,
					"order_status": order.status,
				})
		
		except Exception as e:
			return _json_error(str(e), status=400)

