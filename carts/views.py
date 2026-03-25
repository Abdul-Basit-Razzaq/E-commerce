import json
from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_http_methods
from django.utils.decorators import method_decorator
from django.shortcuts import get_object_or_404
from django.core.paginator import Paginator

from .models import Product, Cart, CartItem, ProductCategory

def _json_response(data, status=200):
    return JsonResponse(data, status=status, safe=False)

def _json_error(message: str, status: int = 400):
    return JsonResponse({"error": message}, status=status)

def _parse_json(request):
    try:
        return json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return {}

class ProductListView(View):
    def get(self, request):
        products = Product.objects.filter(is_active=True).order_by('-created_at')
        
        # Simple Search
        query = request.GET.get('q')
        if query:
            products = products.filter(name__icontains=query)

        # Pagination
        paginator = Paginator(products, 20)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        data = []
        for p in page_obj:
            data.append({
                "id": p.id,
                "name": p.name,
                "price": float(p.price),
                "image_url": p.image_url,
                "slug": p.slug,
                "sku": p.sku,
            })
        
        return _json_response({
            "results": data,
            "count": paginator.count,
            "num_pages": paginator.num_pages,
            "next": page_obj.has_next(),
            "previous": page_obj.has_previous(),
        })

class ProductDetailView(View):
    def get(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        return _json_response({
            "id": product.id,
            "name": product.name,
            "description": product.description,
            "price": float(product.price),
            "stock": product.stock,
            "image_url": product.image_url,
            "sku": product.sku,
            "category": product.category.name if product.category else None,
        })

@method_decorator(csrf_exempt, name='dispatch')
class CartView(View):
    def get_cart(self, request):
        if not request.user.is_authenticated:
            return None
        # Get or create open cart
        cart, _ = Cart.objects.get_or_create(
            user=request.user, 
            status=Cart.Status.OPEN
        )
        return cart

    def get(self, request):
        cart = self.get_cart(request)
        if not cart:
            return _json_error("Authentication required or no cart", status=401)
        
        items = []
        total = 0
        for item in cart.items.select_related('product').all():
            line_total = item.quantity * item.product.price
            total += line_total
            items.append({
                "id": item.id,
                "product_id": item.product.id,
                "product_name": item.product.name,
                "product_price": float(item.product.price),
                "product_image": item.product.image_url,
                "quantity": item.quantity,
                "line_total": float(line_total),
            })
        
        return _json_response({
            "id": cart.id,
            "status": cart.status,
            "items": items,
            "total": float(total)
        })

@method_decorator(csrf_exempt, name='dispatch')
class CartItemView(View):
    def post(self, request):
        if not request.user.is_authenticated:
            return _json_error("Authentication required", status=401)
        
        data = _parse_json(request)
        product_id = data.get("product_id")
        quantity = int(data.get("quantity", 1))

        if not product_id:
            return _json_error("product_id required")
        
        product = get_object_or_404(Product, pk=product_id)
        cart, _ = Cart.objects.get_or_create(user=request.user, status=Cart.Status.OPEN)

        item, created = CartItem.objects.get_or_create(cart=cart, product=product)
        if not created:
            item.quantity += quantity
        else:
            item.quantity = quantity
        item.save()

        return _json_response({"message": "Item added", "item_id": item.id, "quantity": item.quantity})

    def delete(self, request, pk):
        if not request.user.is_authenticated:
            return _json_error("Authentication required", status=401)
        
        item = get_object_or_404(CartItem, pk=pk, cart__user=request.user, cart__status=Cart.Status.OPEN)
        item.delete()
        return _json_response({"message": "Item removed"})

    def patch(self, request, pk):
        if not request.user.is_authenticated:
             return _json_error("Authentication required", status=401)
        
        data = _parse_json(request)
        quantity = data.get("quantity")
        
        if quantity is None or quantity < 1:
             return _json_error("Valid quantity required")

        item = get_object_or_404(CartItem, pk=pk, cart__user=request.user, cart__status=Cart.Status.OPEN)
        item.quantity = int(quantity)
        item.save()
        return _json_response({"message": "Item updated", "quantity": item.quantity})


@csrf_exempt
@require_POST
def upload_product_image_view(request, product_id: int):
    if not request.user.is_authenticated:
        return _json_error("authentication required", status=401)
    # Allow staff or just for testing purposes open it up if needed, but strictly per code request user profile
    # The requirement says "Enable product image uploads from the frontend". Usually this is an admin action, 
    # but for simplicity I will verify staff status as per original code.
    if not request.user.is_staff:
        # For the sake of the user request "Enable product image uploads from the frontend", 
        # I'm going to assume they might want to do it easily. 
        # But securely, it should be staff. I'll stick to staff for Products.
        return _json_error("admin only", status=403)

    file = request.FILES.get("file")
    if not file:
        return _json_error("file is required", status=400)

    try:
        product = Product.objects.get(pk=product_id)
    except Product.DoesNotExist:
        return _json_error("product not found", status=404)

    product.image.save(file.name, file)
    product.refresh_image_url()
    product.save(update_fields=["image", "image_url", "updated_at"])

    return JsonResponse({"url": product.image_url or (product.image.url if product.image else "")})
