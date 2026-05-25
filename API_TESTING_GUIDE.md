# FarmConnect Backend - API Testing Guide

## Overview
Complete guide for testing FarmConnect API endpoints with examples and Postman collection.

---

## Prerequisites

1. **MongoDB** - Running on `mongodb://localhost:27017`
2. **Python 3.8+** - Installed and configured
3. **Postman** - For API testing (optional but recommended)

---

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start MongoDB
```bash
mongod
```

### 3. Run Backend
```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Access API Docs
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

## API Endpoints Reference

### Authentication Endpoints

#### POST /api/register
**Register a new user**

```json
{
  "name": "Rajesh Kumar",
  "phone": "9876543210",
  "password": "password123",
  "role": "farmer",
  "location": "Bangalore",
  "state": "Karnataka"
}
```

**Response (201):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "507f1f77bcf86cd799439011",
    "name": "Rajesh Kumar",
    "phone": "9876543210",
    "role": "farmer",
    "location": "Bangalore",
    "state": "Karnataka"
  }
}
```

#### POST /api/login
**Login user**

```json
{
  "phone": "9876543210",
  "password": "password123"
}
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "507f1f77bcf86cd799439011",
    "name": "Rajesh Kumar",
    "phone": "9876543210",
    "role": "farmer",
    "location": "Bangalore",
    "state": "Karnataka"
  }
}
```

#### GET /api/me
**Get current user profile** (Requires Authorization)

**Headers:**
```
Authorization: Bearer {access_token}
```

**Response (200):**
```json
{
  "id": "507f1f77bcf86cd799439011",
  "name": "Rajesh Kumar",
  "phone": "9876543210",
  "role": "farmer",
  "location": "Bangalore",
  "state": "Karnataka"
}
```

#### PUT /api/me
**Update user profile** (Requires Authorization)

```json
{
  "name": "Rajesh Kumar Updated",
  "location": "Mysore",
  "state": "Karnataka"
}
```

**Response (200):**
```json
{
  "id": "507f1f77bcf86cd799439011",
  "name": "Rajesh Kumar Updated",
  "phone": "9876543210",
  "role": "farmer",
  "location": "Mysore",
  "state": "Karnataka"
}
```

---

### Product Endpoints

#### POST /api/products
**Create new product** (Farmer only, Requires Authorization)

```json
{
  "name": "Fresh Tomatoes",
  "description": "Organic fresh tomatoes from our farm",
  "price_per_unit": 50.0,
  "unit": "kg",
  "quantity_available": 100.0,
  "category": "vegetables",
  "location": "Bangalore",
  "state": "Karnataka",
  "image_url": "/static/images/tomatoes.jpg"
}
```

**Response (201):**
```json
{
  "id": "507f1f77bcf86cd799439012",
  "name": "Fresh Tomatoes",
  "description": "Organic fresh tomatoes from our farm",
  "price_per_unit": 50.0,
  "unit": "kg",
  "quantity_available": 100.0,
  "category": "vegetables",
  "location": "Bangalore",
  "state": "Karnataka",
  "image_url": "/static/images/tomatoes.jpg",
  "farmer_id": "507f1f77bcf86cd799439011",
  "farmer_name": "Rajesh Kumar",
  "farmer_phone": "9876543210",
  "created_at": "2024-05-24T10:30:00.000000"
}
```

#### GET /api/products
**Get all products with filters**

Query Parameters:
- `category`: Filter by category (vegetables, fruits, grains, dairy, spices, other)
- `state`: Filter by state
- `search`: Search in name and description
- `min_price`: Minimum price
- `max_price`: Maximum price
- `limit`: Number of results (default: 50)

**Example:**
```
GET /api/products?category=vegetables&state=Karnataka&limit=20
```

**Response (200):**
```json
[
  {
    "id": "507f1f77bcf86cd799439012",
    "name": "Fresh Tomatoes",
    "description": "Organic fresh tomatoes from our farm",
    "price_per_unit": 50.0,
    "unit": "kg",
    "quantity_available": 100.0,
    "category": "vegetables",
    "location": "Bangalore",
    "state": "Karnataka",
    "image_url": "/static/images/tomatoes.jpg",
    "farmer_id": "507f1f77bcf86cd799439011",
    "farmer_name": "Rajesh Kumar",
    "farmer_phone": "9876543210",
    "created_at": "2024-05-24T10:30:00.000000"
  }
]
```

#### GET /api/products/{product_id}
**Get single product**

**Response (200):**
```json
{
  "id": "507f1f77bcf86cd799439012",
  "name": "Fresh Tomatoes",
  "description": "Organic fresh tomatoes from our farm",
  "price_per_unit": 50.0,
  "unit": "kg",
  "quantity_available": 100.0,
  "category": "vegetables",
  "location": "Bangalore",
  "state": "Karnataka",
  "image_url": "/static/images/tomatoes.jpg",
  "farmer_id": "507f1f77bcf86cd799439011",
  "farmer_name": "Rajesh Kumar",
  "farmer_phone": "9876543210",
  "created_at": "2024-05-24T10:30:00.000000"
}
```

#### PUT /api/products/{product_id}
**Update product** (Owner farmer only, Requires Authorization)

```json
{
  "price_per_unit": 55.0,
  "quantity_available": 80.0
}
```

**Response (200):**
```json
{
  "id": "507f1f77bcf86cd799439012",
  "name": "Fresh Tomatoes",
  "description": "Organic fresh tomatoes from our farm",
  "price_per_unit": 55.0,
  "unit": "kg",
  "quantity_available": 80.0,
  "category": "vegetables",
  "location": "Bangalore",
  "state": "Karnataka",
  "image_url": "/static/images/tomatoes.jpg",
  "farmer_id": "507f1f77bcf86cd799439011",
  "farmer_name": "Rajesh Kumar",
  "farmer_phone": "9876543210",
  "created_at": "2024-05-24T10:30:00.000000"
}
```

#### DELETE /api/products/{product_id}
**Delete product** (Owner farmer only, Requires Authorization)

**Response (204):** No content

#### POST /api/products/upload-image
**Upload product image**

**Content-Type:** multipart/form-data

**Response (200):**
```json
{
  "image_url": "/static/images/550e8400-e29b-41d4-a716-446655440000.jpg"
}
```

---

### Order Endpoints

#### POST /api/orders
**Create new order** (Buyer only, Requires Authorization)

```json
{
  "product_id": "507f1f77bcf86cd799439012",
  "quantity": 10.0
}
```

**Response (201):**
```json
{
  "id": "507f1f77bcf86cd799439013",
  "buyer_id": "507f1f77bcf86cd799439020",
  "buyer_name": "Priya Sharma",
  "farmer_id": "507f1f77bcf86cd799439011",
  "farmer_name": "Rajesh Kumar",
  "product_name": "Fresh Tomatoes",
  "unit": "kg",
  "quantity": 10.0,
  "total_price": 500.0,
  "status": "pending",
  "created_at": "2024-05-24T11:45:00.000000"
}
```

#### GET /api/orders/my
**Get my orders** (Requires Authorization)

- If buyer: Returns buyer's purchases
- If farmer: Returns incoming orders

**Response (200):**
```json
[
  {
    "id": "507f1f77bcf86cd799439013",
    "buyer_id": "507f1f77bcf86cd799439020",
    "buyer_name": "Priya Sharma",
    "farmer_id": "507f1f77bcf86cd799439011",
    "farmer_name": "Rajesh Kumar",
    "product_name": "Fresh Tomatoes",
    "unit": "kg",
    "quantity": 10.0,
    "total_price": 500.0,
    "status": "pending",
    "created_at": "2024-05-24T11:45:00.000000"
  }
]
```

#### GET /api/orders/{order_id}
**Get single order** (Requires Authorization)

**Response (200):**
```json
{
  "id": "507f1f77bcf86cd799439013",
  "buyer_id": "507f1f77bcf86cd799439020",
  "buyer_name": "Priya Sharma",
  "farmer_id": "507f1f77bcf86cd799439011",
  "farmer_name": "Rajesh Kumar",
  "product_name": "Fresh Tomatoes",
  "unit": "kg",
  "quantity": 10.0,
  "total_price": 500.0,
  "status": "pending",
  "created_at": "2024-05-24T11:45:00.000000"
}
```

#### PUT /api/orders/{order_id}/status
**Update order status** (Requires Authorization)

Farmer can set: `confirmed`, `shipped`
Buyer can set: `delivered`

```json
{
  "status": "confirmed"
}
```

**Response (200):**
```json
{
  "id": "507f1f77bcf86cd799439013",
  "buyer_id": "507f1f77bcf86cd799439020",
  "buyer_name": "Priya Sharma",
  "farmer_id": "507f1f77bcf86cd799439011",
  "farmer_name": "Rajesh Kumar",
  "product_name": "Fresh Tomatoes",
  "unit": "kg",
  "quantity": 10.0,
  "total_price": 500.0,
  "status": "confirmed",
  "created_at": "2024-05-24T11:45:00.000000"
}
```

---

### Negotiation Endpoints

#### POST /api/negotiate
**Create price negotiation** (Buyer only, Requires Authorization)

```json
{
  "product_id": "507f1f77bcf86cd799439012",
  "offered_price": 45.0,
  "message": "Can you provide bulk discount?"
}
```

**Response (201):**
```json
{
  "id": "507f1f77bcf86cd799439014",
  "buyer_id": "507f1f77bcf86cd799439020",
  "buyer_name": "Priya Sharma",
  "farmer_id": "507f1f77bcf86cd799439011",
  "product_id": "507f1f77bcf86cd799439012",
  "product_name": "Fresh Tomatoes",
  "offered_price": 45.0,
  "status": "pending",
  "created_at": "2024-05-24T12:00:00.000000"
}
```

#### GET /api/negotiate/product/{product_id}
**Get negotiations for product** (Requires Authorization)

- If farmer: See all negotiations for their product
- If buyer: See only their own negotiations

**Response (200):**
```json
[
  {
    "id": "507f1f77bcf86cd799439014",
    "buyer_id": "507f1f77bcf86cd799439020",
    "buyer_name": "Priya Sharma",
    "farmer_id": "507f1f77bcf86cd799439011",
    "product_id": "507f1f77bcf86cd799439012",
    "product_name": "Fresh Tomatoes",
    "offered_price": 45.0,
    "status": "pending",
    "created_at": "2024-05-24T12:00:00.000000"
  }
]
```

#### PUT /api/negotiate/{offer_id}
**Accept or reject negotiation** (Farmer only, Requires Authorization)

```json
{
  "status": "accepted"
}
```

**Response (200):**
```json
{
  "id": "507f1f77bcf86cd799439014",
  "buyer_id": "507f1f77bcf86cd799439020",
  "buyer_name": "Priya Sharma",
  "farmer_id": "507f1f77bcf86cd799439011",
  "product_id": "507f1f77bcf86cd799439012",
  "product_name": "Fresh Tomatoes",
  "offered_price": 45.0,
  "status": "accepted",
  "created_at": "2024-05-24T12:00:00.000000"
}
```

---

## Postman Collection

### Import Collection
1. Open Postman
2. Click "Import"
3. Copy the following JSON collection
4. Paste in Postman

```json
{
  "info": {
    "name": "FarmConnect API",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Auth",
      "item": [
        {
          "name": "Register Farmer",
          "request": {
            "method": "POST",
            "header": [
              {"key": "Content-Type", "value": "application/json"}
            ],
            "body": {
              "mode": "raw",
              "raw": "{\"name\":\"Rajesh Kumar\",\"phone\":\"9876543210\",\"password\":\"password123\",\"role\":\"farmer\",\"location\":\"Bangalore\",\"state\":\"Karnataka\"}"
            },
            "url": {"raw": "http://localhost:8000/api/register", "protocol": "http", "host": ["localhost"], "port": ["8000"], "path": ["api", "register"]}
          }
        },
        {
          "name": "Register Buyer",
          "request": {
            "method": "POST",
            "header": [
              {"key": "Content-Type", "value": "application/json"}
            ],
            "body": {
              "mode": "raw",
              "raw": "{\"name\":\"Priya Sharma\",\"phone\":\"9876543211\",\"password\":\"password123\",\"role\":\"buyer\",\"location\":\"Bangalore\",\"state\":\"Karnataka\"}"
            },
            "url": {"raw": "http://localhost:8000/api/register", "protocol": "http", "host": ["localhost"], "port": ["8000"], "path": ["api", "register"]}
          }
        },
        {
          "name": "Login",
          "request": {
            "method": "POST",
            "header": [
              {"key": "Content-Type", "value": "application/json"}
            ],
            "body": {
              "mode": "raw",
              "raw": "{\"phone\":\"9876543210\",\"password\":\"password123\"}"
            },
            "url": {"raw": "http://localhost:8000/api/login", "protocol": "http", "host": ["localhost"], "port": ["8000"], "path": ["api", "login"]}
          }
        },
        {
          "name": "Get Current User",
          "request": {
            "method": "GET",
            "header": [
              {"key": "Authorization", "value": "Bearer YOUR_TOKEN_HERE"}
            ],
            "url": {"raw": "http://localhost:8000/api/me", "protocol": "http", "host": ["localhost"], "port": ["8000"], "path": ["api", "me"]}
          }
        }
      ]
    },
    {
      "name": "Products",
      "item": [
        {
          "name": "Create Product",
          "request": {
            "method": "POST",
            "header": [
              {"key": "Content-Type", "value": "application/json"},
              {"key": "Authorization", "value": "Bearer YOUR_FARMER_TOKEN_HERE"}
            ],
            "body": {
              "mode": "raw",
              "raw": "{\"name\":\"Fresh Tomatoes\",\"description\":\"Organic fresh tomatoes from our farm\",\"price_per_unit\":50.0,\"unit\":\"kg\",\"quantity_available\":100.0,\"category\":\"vegetables\",\"location\":\"Bangalore\",\"state\":\"Karnataka\",\"image_url\":\"\"}"
            },
            "url": {"raw": "http://localhost:8000/api/products", "protocol": "http", "host": ["localhost"], "port": ["8000"], "path": ["api", "products"]}
          }
        },
        {
          "name": "Get All Products",
          "request": {
            "method": "GET",
            "url": {"raw": "http://localhost:8000/api/products?category=vegetables&state=Karnataka&limit=20", "protocol": "http", "host": ["localhost"], "port": ["8000"], "path": ["api", "products"], "query": [{"key": "category", "value": "vegetables"}, {"key": "state", "value": "Karnataka"}, {"key": "limit", "value": "20"}]}
          }
        },
        {
          "name": "Get Product by ID",
          "request": {
            "method": "GET",
            "url": {"raw": "http://localhost:8000/api/products/{product_id}", "protocol": "http", "host": ["localhost"], "port": ["8000"], "path": ["api", "products", "{product_id}"]}
          }
        }
      ]
    },
    {
      "name": "Orders",
      "item": [
        {
          "name": "Create Order",
          "request": {
            "method": "POST",
            "header": [
              {"key": "Content-Type", "value": "application/json"},
              {"key": "Authorization", "value": "Bearer YOUR_BUYER_TOKEN_HERE"}
            ],
            "body": {
              "mode": "raw",
              "raw": "{\"product_id\":\"PRODUCT_ID_HERE\",\"quantity\":10.0}"
            },
            "url": {"raw": "http://localhost:8000/api/orders", "protocol": "http", "host": ["localhost"], "port": ["8000"], "path": ["api", "orders"]}
          }
        },
        {
          "name": "Get My Orders",
          "request": {
            "method": "GET",
            "header": [
              {"key": "Authorization", "value": "Bearer YOUR_TOKEN_HERE"}
            ],
            "url": {"raw": "http://localhost:8000/api/orders/my", "protocol": "http", "host": ["localhost"], "port": ["8000"], "path": ["api", "orders", "my"]}
          }
        }
      ]
    },
    {
      "name": "Negotiations",
      "item": [
        {
          "name": "Create Negotiation",
          "request": {
            "method": "POST",
            "header": [
              {"key": "Content-Type", "value": "application/json"},
              {"key": "Authorization", "value": "Bearer YOUR_BUYER_TOKEN_HERE"}
            ],
            "body": {
              "mode": "raw",
              "raw": "{\"product_id\":\"PRODUCT_ID_HERE\",\"offered_price\":45.0,\"message\":\"Can you provide bulk discount?\"}"
            },
            "url": {"raw": "http://localhost:8000/api/negotiate", "protocol": "http", "host": ["localhost"], "port": ["8000"], "path": ["api", "negotiate"]}
          }
        }
      ]
    }
  ]
}
```

---

## Testing Workflow

### 1. Complete User Flow

**Step 1: Register as Farmer**
```
POST /api/register
{
  "name": "Rajesh Kumar",
  "phone": "9876543210",
  "password": "password123",
  "role": "farmer",
  "location": "Bangalore",
  "state": "Karnataka"
}
```
Save the `access_token` as `FARMER_TOKEN`

**Step 2: Register as Buyer**
```
POST /api/register
{
  "name": "Priya Sharma",
  "phone": "9876543211",
  "password": "password123",
  "role": "buyer",
  "location": "Bangalore",
  "state": "Karnataka"
}
```
Save the `access_token` as `BUYER_TOKEN`

**Step 3: Farmer Creates Product**
```
POST /api/products
Header: Authorization: Bearer FARMER_TOKEN
{
  "name": "Fresh Tomatoes",
  "description": "Organic fresh tomatoes from our farm",
  "price_per_unit": 50.0,
  "unit": "kg",
  "quantity_available": 100.0,
  "category": "vegetables",
  "location": "Bangalore",
  "state": "Karnataka"
}
```
Save the `id` as `PRODUCT_ID`

**Step 4: Buyer Browses Products**
```
GET /api/products?category=vegetables&state=Karnataka
```

**Step 5: Buyer Creates Order**
```
POST /api/orders
Header: Authorization: Bearer BUYER_TOKEN
{
  "product_id": "PRODUCT_ID",
  "quantity": 10.0
}
```
Save the `id` as `ORDER_ID`

**Step 6: Farmer Confirms Order**
```
PUT /api/orders/ORDER_ID/status
Header: Authorization: Bearer FARMER_TOKEN
{
  "status": "confirmed"
}
```

**Step 7: Farmer Ships Order**
```
PUT /api/orders/ORDER_ID/status
Header: Authorization: Bearer FARMER_TOKEN
{
  "status": "shipped"
}
```

**Step 8: Buyer Marks as Delivered**
```
PUT /api/orders/ORDER_ID/status
Header: Authorization: Bearer BUYER_TOKEN
{
  "status": "delivered"
}
```

### 2. Negotiation Flow

**Step 1: Buyer Creates Negotiation**
```
POST /api/negotiate
Header: Authorization: Bearer BUYER_TOKEN
{
  "product_id": "PRODUCT_ID",
  "offered_price": 45.0,
  "message": "Can you provide bulk discount?"
}
```
Save the `id` as `NEGOTIATION_ID`

**Step 2: Farmer Views Negotiations**
```
GET /api/negotiate/product/PRODUCT_ID
Header: Authorization: Bearer FARMER_TOKEN
```

**Step 3: Farmer Accepts Negotiation**
```
PUT /api/negotiate/NEGOTIATION_ID
Header: Authorization: Bearer FARMER_TOKEN
{
  "status": "accepted"
}
```
This automatically creates an order with the negotiated price.

---

## Error Responses

### 401 Unauthorized
```json
{
  "detail": "Could not validate credentials"
}
```

### 403 Forbidden
```json
{
  "detail": "Only farmers can create products"
}
```

### 404 Not Found
```json
{
  "detail": "Product not found"
}
```

### 409 Conflict
```json
{
  "detail": "Phone number already registered"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "name"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

---

## Summary

- **Total Endpoints:** 16
- **Authentication:** JWT with 7-day expiry
- **Database:** MongoDB with proper indexing
- **Error Handling:** Comprehensive error responses
- **Security:** Role-based access control, password hashing
