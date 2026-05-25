# FarmConnect Backend API

Professional FastAPI + MongoDB backend for **FarmConnect** — a platform connecting farmers directly with buyers and removing middlemen.

## Features

✓ **User Management**
- Farmer and Buyer registration/login
- JWT authentication (7-day expiry)
- Secure password hashing with bcrypt
- User profile management

✓ **Product Catalog**
- Create, read, update, delete products
- Rich filtering (category, state, price range)
- Full-text search on name and description
- Product image upload support
- Quantity tracking

✓ **Orders**
- Create orders with automatic quantity reduction
- Order status management (pending → confirmed → shipped → delivered)
- Buyer purchase history
- Farmer incoming orders

✓ **Price Negotiations**
- Buyer-initiated price negotiations
- Farmer review and accept/reject
- Automatic order creation on acceptance
- Single active negotiation per buyer per product

✓ **Architecture**
- RESTful API design
- Modular route structure
- Comprehensive error handling
- CORS enabled for frontend integration
- Production-ready code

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

### 4. Access API
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

---

## Project Structure

```
backend/
├── main.py              # FastAPI app, CORS, static files
├── database.py          # MongoDB connection & indexes
├── models.py            # Pydantic models
├── auth.py              # JWT authentication
├── static/images/       # Uploaded product images
└── routes/
    ├── user.py          # Authentication endpoints
    ├── product.py       # Product management
    ├── order.py         # Order handling
    └── negotiation.py   # Price negotiations
```

---

## API Endpoints

### Authentication (5 endpoints)
```
POST   /api/register          # Register new user
POST   /api/login             # Login user
GET    /api/me                # Get current user (auth required)
PUT    /api/me                # Update profile (auth required)
```

### Products (6 endpoints)
```
POST   /api/products          # Create product (farmer only)
GET    /api/products          # List products with filters
GET    /api/products/{id}     # Get single product
PUT    /api/products/{id}     # Update product (owner only)
DELETE /api/products/{id}     # Delete product (owner only)
POST   /api/products/upload-image  # Upload product image
```

### Orders (4 endpoints)
```
POST   /api/orders            # Create order (buyer only)
GET    /api/orders/my         # Get my orders
GET    /api/orders/{id}       # Get single order
PUT    /api/orders/{id}/status    # Update order status
```

### Negotiations (3 endpoints)
```
POST   /api/negotiate         # Create negotiation (buyer)
GET    /api/negotiate/product/{id}  # Get negotiations
PUT    /api/negotiate/{id}    # Accept/reject negotiation (farmer)
```

**Total: 18 endpoints**

---

## Database Collections

### users
```javascript
{
  _id: ObjectId,
  name: string,
  phone: string (unique),
  password: string (hashed),
  role: "farmer" | "buyer",
  location: string,
  state: string,
  created_at: timestamp
}
```

### products
```javascript
{
  _id: ObjectId,
  name: string,
  description: string,
  price_per_unit: number,
  unit: "kg" | "dozen" | "piece" | "quintal" | "litre",
  quantity_available: number,
  category: "vegetables" | "fruits" | "grains" | "dairy" | "spices" | "other",
  location: string,
  state: string,
  image_url: string,
  farmer_id: ObjectId,
  farmer_name: string,
  farmer_phone: string,
  created_at: timestamp
}
```

### orders
```javascript
{
  _id: ObjectId,
  buyer_id: ObjectId,
  buyer_name: string,
  farmer_id: ObjectId,
  farmer_name: string,
  product_id: ObjectId,
  product_name: string,
  unit: string,
  quantity: number,
  total_price: number,
  status: "pending" | "confirmed" | "shipped" | "delivered",
  created_at: timestamp
}
```

### negotiations
```javascript
{
  _id: ObjectId,
  buyer_id: ObjectId,
  buyer_name: string,
  farmer_id: ObjectId,
  product_id: ObjectId,
  product_name: string,
  offered_price: number,
  message: string,
  status: "pending" | "accepted" | "rejected",
  created_at: timestamp
}
```

---

## Authentication

**JWT Configuration:**
- Algorithm: HS256
- Expiry: 7 days
- Secret Key: `farmconnect-secret-2024`
- Token Type: Bearer

**Usage:**
```bash
curl -H "Authorization: Bearer YOUR_TOKEN" http://localhost:8000/api/me
```

---

## Example Usage

### Register & Login

```bash
# Register as farmer
curl -X POST http://localhost:8000/api/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Rajesh Kumar",
    "phone": "9876543210",
    "password": "pass123",
    "role": "farmer",
    "location": "Bangalore",
    "state": "Karnataka"
  }'

# Login
curl -X POST http://localhost:8000/api/login \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "9876543210",
    "password": "pass123"
  }'
```

### Create & Browse Products

```bash
# Create product (as farmer)
curl -X POST http://localhost:8000/api/products \
  -H "Authorization: Bearer FARMER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Fresh Tomatoes",
    "description": "Organic tomatoes",
    "price_per_unit": 50,
    "unit": "kg",
    "quantity_available": 100,
    "category": "vegetables",
    "location": "Bangalore",
    "state": "Karnataka"
  }'

# Get all products
curl http://localhost:8000/api/products?category=vegetables&state=Karnataka
```

### Place Order

```bash
# Create order (as buyer)
curl -X POST http://localhost:8000/api/orders \
  -H "Authorization: Bearer BUYER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": "PRODUCT_ID",
    "quantity": 10
  }'
```

---

## Error Handling

All endpoints return appropriate HTTP status codes:

- **200** - Success
- **201** - Created
- **204** - No Content (DELETE)
- **400** - Bad Request
- **401** - Unauthorized
- **403** - Forbidden
- **404** - Not Found
- **409** - Conflict
- **422** - Validation Error
- **500** - Internal Server Error

---

## File Uploads

**Product Image Upload:**
```bash
curl -X POST http://localhost:8000/api/products/upload-image \
  -F "image=@/path/to/image.jpg"

# Response
{
  "image_url": "/static/images/550e8400-e29b-41d4-a716-446655440000.jpg"
}
```

---

## Security Features

✓ Password hashing with bcrypt  
✓ JWT token-based authentication  
✓ Role-based access control  
✓ Input validation with Pydantic  
✓ CORS protection  
✓ SQL injection prevention (MongoDB native)  
✓ Unique phone constraint  
✓ Permission checks on sensitive operations  

---

## Performance

- **Database Indexes:** 4 indexes for optimal query performance
- **Text Search:** Full-text search on products
- **Connection Pooling:** MongoDB connection management
- **Async Support:** FastAPI async/await support
- **Static Files:** Efficient image serving

---

## Testing

See `API_TESTING_GUIDE.md` for:
- Complete Postman collection
- Step-by-step testing workflows
- Example requests/responses
- Testing with curl and Python

---

## Deployment

See `SETUP_GUIDE.md` for:
- Production setup with Gunicorn
- Systemd service configuration
- MongoDB Atlas cloud setup
- Security checklist
- Performance optimization

---

## Tech Stack

- **Framework:** FastAPI 0.110.0
- **Database:** MongoDB 4.4+
- **Authentication:** Python-Jose (JWT)
- **Password Hashing:** Passlib (Bcrypt)
- **Validation:** Pydantic v2
- **Server:** Uvicorn 0.29.0
- **File Upload:** Multipart
- **Async:** Aiofiles

---

## Status Codes Reference

| Status | Meaning | Scenario |
|--------|---------|----------|
| 201 | Created | User registered, product created, order placed |
| 400 | Bad Request | Invalid input, insufficient quantity |
| 401 | Unauthorized | Missing/invalid token, wrong password |
| 403 | Forbidden | Only farmer can create products, wrong role |
| 404 | Not Found | Product/order/user not found |
| 409 | Conflict | Duplicate phone, active negotiation exists |

---

## API Documentation

Interactive documentation available at:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **OpenAPI Schema:** http://localhost:8000/openapi.json

---

## Configuration

Default configuration in `backend/auth.py`:
```python
SECRET_KEY = "farmconnect-secret-2024"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_DAYS = 7
```

MongoDB connection in `backend/database.py`:
```python
MONGODB_URL = "mongodb://localhost:27017"
DATABASE_NAME = "farmconnect"
```

---

## Development

### Run with Auto-reload
```bash
uvicorn backend.main:app --reload
```

### Run Tests
```bash
pytest tests/
```

### Format Code
```bash
black backend/
```

### Lint Code
```bash
flake8 backend/
```

---

## Future Enhancements

- [ ] Reviews and ratings system
- [ ] Payment integration (Razorpay/Stripe)
- [ ] SMS notifications
- [ ] Advanced analytics dashboard
- [ ] ML-based price suggestions
- [ ] Real-time notifications (WebSockets)
- [ ] Mobile app integration
- [ ] Analytics and reporting

---

## Support & Documentation

- **Setup:** See `SETUP_GUIDE.md`
- **Testing:** See `API_TESTING_GUIDE.md`
- **API Docs:** http://localhost:8000/docs

---

## License

MIT License - Feel free to use for commercial projects

---

## Author

FarmConnect Backend Team

---

**Created:** May 2024  
**Version:** 1.0.0  
**Status:** Production Ready ✓
