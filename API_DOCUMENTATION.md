# E-Commerce System - Complete API Documentation

## Base URL
```
http://localhost:8000/api/
```

---

## 1. Authentication APIs

### 1.1 Send OTP for Signup
```
POST /users/signup/send-otp/
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword",
  "phone": "+923001234567",
  "first_name": "Ahmad",
  "last_name": "Khan"
}

Response:
{
  "message": "OTP sent",
  "expires_at": "2026-01-30T15:30:00Z"
}
```

### 1.2 Verify OTP
```
POST /users/signup/verify-otp/
Content-Type: application/json

{
  "email": "user@example.com",
  "otp": "123456"
}

Response:
{
  "message": "Signup verified"
}
```

### 1.3 Login
```
POST /users/login/
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword"
}

Response:
{
  "message": "Logged in",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "name": "Ahmad Khan",
    "role": "CUSTOMER"
  }
}
```

### 1.4 Logout
```
POST /users/logout/

Response:
{
  "message": "Logged out"
}
```

### 1.5 Get Profile
```
GET /users/profile/
Authorization: Bearer <token>

Response:
{
  "id": 1,
  "email": "user@example.com",
  "first_name": "Ahmad",
  "last_name": "Khan",
  "phone_number": "+923001234567",
  "role": "CUSTOMER",
  "avatar_url": "https://res.cloudinary.com/..."
}
```

---

## 2. Address Management APIs

### 2.1 List All Addresses
```
GET /users/addresses/
Authorization: Bearer <token>

Response:
{
  "addresses": [
    {
      "id": 1,
      "address_type": "HOME",
      "title": "Home Address",
      "city": "Karachi",
      "postal_code": "75500",
      "is_default": true,
      "address_line1": "123 Main Street",
      "address_line2": "Apt 4B",
      "state": "Sindh",
      "country": "Pakistan"
    }
  ],
  "default_address_id": 1,
  "count": 1
}
```

### 2.2 Create New Address
```
POST /users/addresses/
Authorization: Bearer <token>
Content-Type: application/json

{
  "address_type": "HOME",
  "title": "My Home",
  "address_line1": "123 Main Street",
  "address_line2": "Apt 4B",
  "city": "Karachi",
  "state": "Sindh",
  "postal_code": "75500",
  "country": "Pakistan",
  "is_default": true
}

Response (201):
{
  "success": true,
  "message": "Address created successfully",
  "address": {
    "id": 1,
    "address_type": "HOME",
    "title": "My Home",
    "full_address": "123 Main Street, Apt 4B, Karachi, Sindh, 75500, Pakistan",
    "is_default": true
  }
}
```

### 2.3 Get Specific Address
```
GET /users/addresses/1/
Authorization: Bearer <token>

Response:
{
  "id": 1,
  "address_type": "HOME",
  "title": "My Home",
  "address_line1": "123 Main Street",
  "address_line2": "Apt 4B",
  "city": "Karachi",
  "state": "Sindh",
  "postal_code": "75500",
  "country": "Pakistan",
  "is_default": true,
  "full_address": "123 Main Street, Apt 4B, Karachi, Sindh, 75500, Pakistan"
}
```

### 2.4 Update Address
```
PUT /users/addresses/1/
Authorization: Bearer <token>
Content-Type: application/json

{
  "city": "Islamabad",
  "is_default": false
}

Response:
{
  "success": true,
  "message": "Address updated successfully",
  "address": {
    "id": 1,
    "full_address": "123 Main Street, Apt 4B, Islamabad, Sindh, 75500, Pakistan",
    "is_default": false
  }
}
```

### 2.5 Delete Address
```
DELETE /users/addresses/1/
Authorization: Bearer <token>

Response:
{
  "success": true,
  "message": "Address deleted successfully"
}
```

---

## 3. Payment APIs

### 3.1 Get Available Payment Methods
```
GET /payments/methods/

Response:
{
  "payment_methods": {
    "COD": "Cash on Delivery (COD)",
    "BANK_TRANSFER": "Direct Bank Transfer"
  }
}
```

### 3.2 Initiate Payment
```
POST /payments/initiate/
Authorization: Bearer <token>
Content-Type: application/json

{
  "order_id": 1,
  "payment_method": "COD"
}

Response (201):
{
  "success": true,
  "payment_id": 1,
  "order_id": 1,
  "amount": "2500.00",
  "method": "COD",
  "status": "PENDING",
  "message": "Order placed. Payment will be collected on delivery."
}
```

### 3.3 Check Payment Status
```
GET /payments/1/status/
Authorization: Bearer <token>

Response:
{
  "payment_id": 1,
  "order_id": 1,
  "amount": "2500.00",
  "method": "COD",
  "status": "PENDING",
  "created_at": "2026-01-30T10:00:00Z",
  "completed_at": null
}
```

### 3.4 Verify Payment (Admin Only)
```
POST /payments/1/verify/
Authorization: Bearer <admin_token>
Content-Type: application/json

{}

Response:
{
  "success": true,
  "message": "Payment verified and order confirmed",
  "payment_id": 1,
  "order_status": "CONFIRMED"
}
```

---

## 4. Product APIs

### 4.1 List Products
```
GET /products/?category=electronics&price_min=1000&price_max=10000&search=phone&sort=price

Response:
{
  "products": [
    {
      "id": 1,
      "name": "iPhone 13",
      "price": "2500.00",
      "category": "electronics",
      "image_url": "https://res.cloudinary.com/...",
      "stock": 50,
      "is_active": true
    }
  ],
  "total": 1,
  "page": 1
}
```

### 4.2 Get Product Details
```
GET /products/1/

Response:
{
  "id": 1,
  "name": "iPhone 13",
  "slug": "iphone-13",
  "price": "2500.00",
  "description": "Latest iPhone model",
  "category": "electronics",
  "image_url": "https://res.cloudinary.com/...",
  "stock": 50,
  "is_active": true
}
```

---

## 5. Cart APIs

### 5.1 Get Cart
```
GET /cart/
Authorization: Bearer <token>

Response:
{
  "id": 1,
  "items": [
    {
      "id": 1,
      "product": {
        "id": 1,
        "name": "iPhone 13",
        "price": "2500.00"
      },
      "quantity": 2,
      "subtotal": "5000.00"
    }
  ],
  "total": "5000.00",
  "status": "OPEN"
}
```

### 5.2 Add to Cart
```
POST /cart/items/
Authorization: Bearer <token>
Content-Type: application/json

{
  "product_id": 1,
  "quantity": 2
}

Response (201):
{
  "success": true,
  "message": "Item added to cart"
}
```

### 5.3 Update Cart Item
```
PUT /cart/items/1/
Authorization: Bearer <token>
Content-Type: application/json

{
  "quantity": 3
}

Response:
{
  "success": true,
  "message": "Cart item updated"
}
```

### 5.4 Remove from Cart
```
DELETE /cart/items/1/
Authorization: Bearer <token>

Response:
{
  "success": true,
  "message": "Item removed from cart"
}
```

---

## 6. Order APIs

### 6.1 Create Order
```
POST /orders/
Authorization: Bearer <token>
Content-Type: application/json

{
  "shipping_address_id": 1,
  "payment_method": "COD"
}

Response (201):
{
  "success": true,
  "order": {
    "id": 1,
    "status": "PENDING",
    "total": "5000.00",
    "placed_at": "2026-01-30T10:00:00Z"
  },
  "payment": {
    "id": 1,
    "status": "PENDING"
  }
}
```

### 6.2 Get Order Details
```
GET /orders/1/
Authorization: Bearer <token>

Response:
{
  "id": 1,
  "status": "PENDING",
  "subtotal": "5000.00",
  "tax": "0.00",
  "shipping_fee": "0.00",
  "total": "5000.00",
  "items": [
    {
      "product": "iPhone 13",
      "quantity": 2,
      "unit_price": "2500.00",
      "line_total": "5000.00"
    }
  ],
  "payment_method": "COD",
  "placed_at": "2026-01-30T10:00:00Z"
}
```

### 6.3 List Orders
```
GET /orders/?status=PENDING&page=1
Authorization: Bearer <token>

Response:
{
  "orders": [
    {
      "id": 1,
      "status": "PENDING",
      "total": "5000.00",
      "placed_at": "2026-01-30T10:00:00Z"
    }
  ],
  "total": 1,
  "page": 1
}
```

---

## Error Responses

### 401 Unauthorized
```json
{
  "error": "Authentication required"
}
```

### 400 Bad Request
```json
{
  "error": "Shipping address required"
}
```

### 404 Not Found
```json
{
  "error": "Order not found"
}
```

---

## Payment Methods for Pakistan

### Cash on Delivery (COD)
- Default payment method
- No upfront payment required
- Payment collected during delivery
- Order status: PENDING → CONFIRMED (after payment verification)

### Direct Bank Transfer
- Manual payment method
- Admin provides bank details
- Admin verifies transfer
- Order status: PENDING → CONFIRMED (after admin verification)

Bank Details will be shown in payment response:
```json
{
  "bank_details": {
    "bank_name": "HBL / NBP / UBL",
    "account_holder": "Your Company Name",
    "account_number": "XXXX-XXXX-XXXX-XXXX",
    "iban": "PK94XXXX...",
    "swift_code": "HBLKPK22"
  }
}
```

---

## Future Payment Methods (Ready to Integrate)

- Stripe (International)
- Razorpay (International)
- JazzCash (Pakistan)
- EasyPaisa (Pakistan)

Add new payment gateway by:
1. Creating a new gateway class inheriting from `PaymentGateway`
2. Implementing `initiate_payment()`, `verify_payment()`, `refund_payment()`
3. Registering with `PaymentGatewayFactory`
