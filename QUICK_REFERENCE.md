# FarmConnect Backend - Quick Reference

## 📦 Installation (5 minutes)

```bash
# Navigate to project
cd c:\Users\pushk\Desktop\Minor

# Install dependencies
pip install -r requirements.txt

# Start MongoDB (in another terminal)
mongod

# Run backend
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

# Test in browser
# http://localhost:8000/docs
```

---

## 🗂️ File Structure

```
Minor/
├── backend/
│   ├── main.py              # FastAPI app
│   ├── database.py          # MongoDB setup
│   ├── models.py            # Pydantic models
│   ├── auth.py              # JWT & bcrypt
│   ├── routes/
│   │   ├── user.py          # Auth endpoints
│   │   ├── product.py       # Product CRUD
│   │   ├── order.py         # Order management
│   │   └── negotiation.py   # Negotiations
│   └── static/images/       # Uploads
│
├── requirements.txt         # Dependencies
├── test_api_examples.py     # Test script
└── Docs/
    ├── README.md
    ├── SETUP_GUIDE.md
    ├── API_TESTING_GUIDE.md
    └── PROJECT_SUMMARY.md
```

---

## 🔌 API Quick Reference

### Register & Login
```bash
# Register
POST /api/register
{
  "name": "John",
  "phone": "9876543210",
  "password": "pass123",
  "role": "farmer",
  "location": "Bangalore",
  "state": "Karnataka"
}

# Login
POST /api/login
{"phone": "9876543210", "password": "pass123"}
```

### Products
```bash
# Create (Farmer only)
POST /api/products
Header: Authorization: Bearer TOKEN

# Get all
GET /api/products?category=vegetables&state=Karnataka

# Get one
GET /api/products/{id}

# Update (Owner only)
PUT /api/products/{id}

# Delete (Owner only)
DELETE /api/products/{id}
```

### Orders
```bash
# Create (Buyer only)
POST /api/orders
{"product_id": "...", "quantity": 10}

# Get my orders
GET /api/orders/my

# Update status
PUT /api/orders/{id}/status
{"status": "confirmed"}
```

### Negotiations
```bash
# Create (Buyer)
POST /api/negotiate
{"product_id": "...", "offered_price": 45, "message": "..."}

# Get negotiations
GET /api/negotiate/product/{id}

# Accept/Reject (Farmer)
PUT /api/negotiate/{id}
{"status": "accepted"}
```

---

## 🔑 Authentication

**All authenticated endpoints require:**
```
Header: Authorization: Bearer {token}
```

**Token obtained from:**
- `/api/register` → `access_token`
- `/api/login` → `access_token`

---

## 📚 Model Reference

### UserRegister
```
name: str
phone: str (unique)
password: str
role: "farmer" | "buyer"
location: str
state: str
```

### ProductCreate
```
name: str
description: str
price_per_unit: float
unit: "kg" | "dozen" | "piece" | "quintal" | "litre"
quantity_available: float
category: "vegetables" | "fruits" | "grains" | "dairy" | "spices" | "other"
location: str
state: str
image_url: str (optional)
```

### OrderCreate
```
product_id: str
quantity: float
```

### NegotiationCreate
```
product_id: str
offered_price: float
message: str (optional)
```

---

## 🧪 Testing

### Run Complete Test Suite
```bash
python test_api_examples.py
```

### Test with curl
```bash
# Health
curl http://localhost:8000/health

# Register
curl -X POST http://localhost:8000/api/register \
  -H "Content-Type: application/json" \
  -d '{"name":"John","phone":"9876543210","password":"pass123","role":"farmer","location":"City","state":"State"}'

# Get products
curl http://localhost:8000/api/products
```

### Test with Postman
See `API_TESTING_GUIDE.md` for full collection

---

## 📊 Database

**MongoDB Collections:**
- `users` - User accounts
- `products` - Product listings
- `orders` - Orders
- `negotiations` - Price negotiations

**Indexes:**
- `users.phone` (unique)
- `products.category`
- `products.farmer_id`
- `products` text index on name & description

---

## 🔒 Security

- ✓ JWT tokens (7-day expiry)
- ✓ Bcrypt password hashing
- ✓ Role-based access control
- ✓ Input validation
- ✓ CORS enabled
- ✓ No sensitive data in responses

---

## 🐛 Common Issues

| Issue | Solution |
|-------|----------|
| Can't connect MongoDB | Run `mongod` in terminal |
| Port 8000 in use | Use `--port 8001` |
| Module not found | Run `pip install -r requirements.txt` |
| Permission denied | Check folder permissions |
| CORS errors | Already enabled for all origins |

---

## 📞 Documentation

| File | Purpose |
|------|---------|
| README.md | Overview & features |
| SETUP_GUIDE.md | Installation & deployment |
| API_TESTING_GUIDE.md | Complete API docs |
| PROJECT_SUMMARY.md | Implementation details |
| QUICK_REFERENCE.md | This file |

---

## 🚀 Production Deployment

```bash
# Install Gunicorn
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 backend.main:app

# Use MongoDB Atlas
# Update MONGODB_URL in backend/database.py
```

---

## ✅ Checklist

- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Start MongoDB: `mongod`
- [ ] Run backend: `uvicorn backend.main:app --reload`
- [ ] Access docs: http://localhost:8000/docs
- [ ] Run tests: `python test_api_examples.py`
- [ ] Test endpoints with Postman or curl

---

## 📞 Quick Help

```bash
# Check if backend is running
curl http://localhost:8000/health

# View API documentation
# Open browser: http://localhost:8000/docs

# Stop backend
# Ctrl+C in terminal

# View MongoDB data
mongosh
> use farmconnect
> db.users.find()
> db.products.find()
```

---

## 🎯 API Status Codes

- `200` - Success
- `201` - Created
- `400` - Bad request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not found
- `409` - Conflict
- `500` - Server error

---

## 📈 Performance Tips

1. Use MongoDB Atlas for production
2. Enable caching for products
3. Add rate limiting for API
4. Use CDN for images
5. Monitor database indexes
6. Log all requests

---

## 🔗 Useful Links

- FastAPI: https://fastapi.tiangolo.com/
- MongoDB: https://docs.mongodb.com/
- Pydantic: https://docs.pydantic.dev/
- PyMongo: https://pymongo.readthedocs.io/

---

**Created:** May 24, 2026  
**Version:** 1.0.0  
**Status:** ✓ Production Ready
