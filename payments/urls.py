from django.urls import path
from . import views

urlpatterns = [
    path('methods/', views.InitiatePaymentView.as_view(), name='payment-methods'),
    path('initiate/', views.InitiatePaymentView.as_view(), name='initiate-payment'),
    path('<int:payment_id>/status/', views.VerifyPaymentView.as_view(), name='payment-status'),
    path('<int:payment_id>/verify/', views.VerifyPaymentView.as_view(), name='verify-payment'),
]
