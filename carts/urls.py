from django.urls import path
from . import views

urlpatterns = [
    path('products/', views.ProductListView.as_view(), name='product-list'),
    path('products/<int:pk>/', views.ProductDetailView.as_view(), name='product-detail'),
    path('products/<int:product_id>/image/', views.upload_product_image_view, name='upload-product-image'),
    path('cart/', views.CartView.as_view(), name='cart-detail'),
    path('cart/items/', views.CartItemView.as_view(), name='cart-item-add'),
    path('cart/items/<int:pk>/', views.CartItemView.as_view(), name='cart-item-manage'),
]
