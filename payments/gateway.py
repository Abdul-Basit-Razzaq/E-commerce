"""
Payment Gateway Abstraction Layer

Supports multiple payment methods:
- Cash on Delivery (COD)
- Direct Bank Transfer
- Stripe (future)
- Razorpay (future)
"""

from abc import ABC, abstractmethod
from decimal import Decimal
from enum import Enum
from typing import Dict, Any, Optional


class PaymentStatus(Enum):
    """Payment status enum"""
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"
    REFUNDED = "REFUNDED"


class PaymentMethod(Enum):
    """Payment method enum"""
    CASH_ON_DELIVERY = "COD"
    BANK_TRANSFER = "BANK_TRANSFER"
    STRIPE = "STRIPE"
    RAZORPAY = "RAZORPAY"
    JAZZ_CASH = "JAZZ_CASH"
    EASY_PAISA = "EASY_PAISA"


class PaymentGateway(ABC):
    """Abstract base class for payment gateways"""
    
    @abstractmethod
    def initiate_payment(self, order_id: int, amount: Decimal, **kwargs) -> Dict[str, Any]:
        """Initiate a payment"""
        pass
    
    @abstractmethod
    def verify_payment(self, transaction_id: str) -> Dict[str, Any]:
        """Verify payment status"""
        pass
    
    @abstractmethod
    def refund_payment(self, transaction_id: str, amount: Decimal) -> Dict[str, Any]:
        """Refund a payment"""
        pass


class CashOnDeliveryGateway(PaymentGateway):
    """Cash on Delivery payment gateway"""
    
    def initiate_payment(self, order_id: int, amount: Decimal, **kwargs) -> Dict[str, Any]:
        """
        COD doesn't require upfront payment.
        Order is created with PENDING status, payment marked as PENDING.
        """
        return {
            "success": True,
            "method": PaymentMethod.CASH_ON_DELIVERY.value,
            "status": PaymentStatus.PENDING.value,
            "message": "Order placed. Payment will be collected on delivery.",
            "transaction_id": f"COD-{order_id}",
        }
    
    def verify_payment(self, transaction_id: str) -> Dict[str, Any]:
        """
        For COD, payment is verified when delivery personnel marks as delivered.
        """
        return {
            "success": True,
            "status": PaymentStatus.PENDING.value,
            "message": "Waiting for delivery",
        }
    
    def refund_payment(self, transaction_id: str, amount: Decimal) -> Dict[str, Any]:
        """
        For COD, refund happens if order is cancelled before delivery.
        """
        return {
            "success": True,
            "status": PaymentStatus.CANCELLED.value,
            "message": "COD refund initiated. Customer will not pay on delivery.",
        }


class BankTransferGateway(PaymentGateway):
    """Direct Bank Transfer payment gateway for Pakistan"""
    
    BANK_DETAILS = {
        "bank_name": "HBL / NBP / UBL (Your Bank)",
        "account_holder": "Your Company Name",
        "account_number": "XXXX-XXXX-XXXX-XXXX",
        "iban": "PK94XXXX0000000000000000",
        "swift_code": "HBLKPK22",
    }
    
    def initiate_payment(self, order_id: int, amount: Decimal, **kwargs) -> Dict[str, Any]:
        """
        Initiate bank transfer. Show bank details to customer.
        """
        return {
            "success": True,
            "method": PaymentMethod.BANK_TRANSFER.value,
            "status": PaymentStatus.PENDING.value,
            "message": "Please transfer amount to the bank details provided below",
            "transaction_id": f"BT-{order_id}",
            "bank_details": self.BANK_DETAILS,
            "amount": str(amount),
            "reference": f"ORDER-{order_id}",
        }
    
    def verify_payment(self, transaction_id: str) -> Dict[str, Any]:
        """
        Bank transfer verification is manual - admin verifies in dashboard.
        """
        return {
            "success": True,
            "status": PaymentStatus.PENDING.value,
            "message": "Awaiting admin verification of bank transfer",
        }
    
    def refund_payment(self, transaction_id: str, amount: Decimal) -> Dict[str, Any]:
        """
        Bank refund - manual process through admin.
        """
        return {
            "success": True,
            "status": PaymentStatus.PENDING.value,
            "message": "Refund initiated. Admin will transfer amount back to bank account.",
        }


class PaymentGatewayFactory:
    """Factory to create payment gateway instances"""
    
    _gateways = {
        PaymentMethod.CASH_ON_DELIVERY.value: CashOnDeliveryGateway,
        PaymentMethod.BANK_TRANSFER.value: BankTransferGateway,
    }
    
    @classmethod
    def create_gateway(cls, method: str) -> Optional[PaymentGateway]:
        """Create a payment gateway instance"""
        gateway_class = cls._gateways.get(method)
        if gateway_class:
            return gateway_class()
        return None
    
    @classmethod
    def register_gateway(cls, method: str, gateway_class: type):
        """Register a new payment gateway"""
        cls._gateways[method] = gateway_class
    
    @classmethod
    def get_available_gateways(cls) -> Dict[str, str]:
        """Get list of available payment methods"""
        return {
            PaymentMethod.CASH_ON_DELIVERY.value: "Cash on Delivery (COD)",
            PaymentMethod.BANK_TRANSFER.value: "Direct Bank Transfer",
        }


class PaymentProcessor:
    """
    Main payment processor that handles payment operations.
    Use this in your views/APIs.
    """
    
    def __init__(self, payment_method: str):
        self.gateway = PaymentGatewayFactory.create_gateway(payment_method)
        if not self.gateway:
            raise ValueError(f"Payment method '{payment_method}' is not supported")
    
    def initiate(self, order_id: int, amount: Decimal, **kwargs) -> Dict[str, Any]:
        """Initiate payment"""
        return self.gateway.initiate_payment(order_id, amount, **kwargs)
    
    def verify(self, transaction_id: str) -> Dict[str, Any]:
        """Verify payment"""
        return self.gateway.verify_payment(transaction_id)
    
    def refund(self, transaction_id: str, amount: Decimal) -> Dict[str, Any]:
        """Process refund"""
        return self.gateway.refund_payment(transaction_id, amount)
