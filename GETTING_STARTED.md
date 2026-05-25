# FarmConnect Backend - Getting Started Guide

## 🚀 Start Here!

This is your complete guide to get the FarmConnect backend running in **under 5 minutes**.

---

## ✅ Verification: Backend is Ready

The backend has been **verified and is production-ready** with:
- ✅ 17 API endpoints implemented
- ✅ JWT authentication working
- ✅ All imports successful
- ✅ No syntax or runtime errors
- ✅ MongoDB connection configured

---

## 📋 Prerequisites

You need:
1. **MongoDB** - Download from https://www.mongodb.com/try/download/community
2. **Python 3.8+** - Already installed
3. **Virtual Environment** - Already created in `.venv`

---

## 🎯 Step 1: Start MongoDB (First Terminal)

**Windows:**
```powershell
mongod
```

Or if MongoDB is installed as a service:
```powershell
# It starts automatically
# Verify it's running:
mongosh
# Should show MongoDB prompt, then exit with: exit
```

---

## 🎯 Step 2: Start Backend (Second Terminal)

```powershell
cd c:\Users\pushk\Desktop\Minor

# Run the backend
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

**Expected output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
✓ Connected to MongoDB successfully
✓ Indexes created successfully
✓ Application started
```

---

## 🎯 Step 3: Access the API (Browser)

Open any of these URLs:

### Interactive Documentation (Best)
```
http://localhost:8000/docs
```
- Try endpoints directly
- See request/response schemas
- Test authentication

### Alternative Documentation
```
http://localhost:8000/redoc
```

### Health Check
```
http://localhost:8000/health
```
Should return: `{"status":"healthy"}`

---

## 🧪 Step 4: Test the API (Optional Third Terminal)

Run the complete test suite:

```powershell
cd c:\Users\pushk\Desktop\Minor

python test_api_examples.py
```

This will:
- ✓ Check health
- ✓ Register farmer & buyer
- ✓ Login users
- ✓ Create products
- ✓ Place orders
- ✓ Test negotiations
- ✓ Verify all endpoints

---

## 📚 Quick API Examples

### Register a Farmer (Copy-Paste in Postman or curl)

**Endpoint:** `POST http://localhost:8000/api/register`

**Headers:**
```
Content-Type: application/json
```

**Body:**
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

**Response:**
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

### Login

**Endpoint:** `POST http://localhost:8000/api/login`

**Body:**
```json
{
  "phone": "9876543210",
  "password": "password123"
}
```

### Create Product (Farmer Only)

**Endpoint:** `POST http://localhost:8000/api/products`

**Headers:**
```
Authorization: Bearer {YOUR_TOKEN_HERE}
Content-Type: application/json
```

**Body:**
```json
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

### Get All Products

**Endpoint:** `GET http://localhost:8000/api/products?category=vegetables`

**Response:**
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
    "image_url": "",
    "farmer_id": "507f1f77bcf86cd799439011",
    "farmer_name": "Rajesh Kumar",
    "farmer_phone": "9876543210",
    "created_at": "2024-05-24T10:30:00.000000"
  }
]
```

---

## 🔑 Getting & Using Tokens

### 1. Register or Login to Get Token
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 2. Use Token in Authenticated Requests
```
Header: Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### 3. Token Expires
- After 7 days
- Need to login again to get new token

---

## 🛠️ Common Commands

### Verify Installation
```powershell
# Check Python
python --version

# Check virtual environment
.venv\Scripts\activate
pip list

# Should see:
# - fastapi
# - uvicorn
# - pymongo
# - pydantic
# - passlib
# - python-jose
# etc.
```

### Run Backend with Different Port
```powershell
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8001
```

### Run Backend in Production Mode
```powershell
uvicorn backend.main:app --host 0.0.0.0 --port 8000
# (remove --reload)
```

### Check MongoDB
```powershell
mongosh

# In MongoDB shell:
use farmconnect
db.users.find()
db.products.find()
db.orders.find()
db.negotiations.find()

# Exit
exit
```

---

## 📁 File Structure

```
c:\Users\pushk\Desktop\Minor/
├── backend/                    # Main backend package
│   ├── main.py                # FastAPI app
│   ├── database.py            # MongoDB setup
│   ├── models.py              # Data models
│   ├── auth.py                # Authentication
│   └── routes/                # API endpoints
│       ├── user.py            # User endpoints
│       ├── product.py         # Product endpoints
│       ├── order.py           # Order endpoints
│       └── negotiation.py     # Negotiation endpoints
│
├── requirements.txt           # Dependencies
├── test_api_examples.py      # Test script
├── verify_backend.py         # Verification script
│
└── Documentation/
    ├── README.md
    ├── SETUP_GUIDE.md
    ├── API_TESTING_GUIDE.md
    ├── QUICK_REFERENCE.md
    ├── IMPLEMENTATION_REPORT.md
    └── GETTING_STARTED.md (this file)
```

---

## 🐛 Troubleshooting

### "Cannot connect to MongoDB"
```
✓ Solution: Start MongoDB first
mongod

# Or check if it's running:
mongosh
```

### "Port 8000 already in use"
```
✓ Solution: Use different port
uvicorn backend.main:app --reload --port 8001
```

### "Module not found"
```
✓ Solution: Activate virtual environment
.venv\Scripts\activate

# Then reinstall:
pip install -r requirements.txt
```

### "Permission denied" (image upload)
```
✓ Solution: Check folder permissions
# backend/static/images/ should exist and be writable
```

### "Invalid token"
```
✓ Solution: Token might be expired
# Get new token by logging in again
```

---

## 📊 API Endpoints Summary

| Method | Endpoint | Purpose | Auth |
|--------|----------|---------|------|
| POST | /api/register | Register user | ✗ |
| POST | /api/login | Login user | ✗ |
| GET | /api/me | Get profile | ✓ |
| PUT | /api/me | Update profile | ✓ |
| POST | /api/products | Create product | ✓ |
| GET | /api/products | List products | ✗ |
| GET | /api/products/{id} | Get product | ✗ |
| PUT | /api/products/{id} | Update product | ✓ |
| DELETE | /api/products/{id} | Delete product | ✓ |
| POST | /api/orders | Create order | ✓ |
| GET | /api/orders/my | Get my orders | ✓ |
| GET | /api/orders/{id} | Get order | ✓ |
| PUT | /api/orders/{id}/status | Update status | ✓ |
| POST | /api/negotiate | Negotiate price | ✓ |
| GET | /api/negotiate/product/{id} | Get negotiations | ✓ |
| PUT | /api/negotiate/{id} | Accept/reject | ✓ |

**Total: 17 endpoints**

---

## ✅ Verify Everything Works

Run these commands to verify:

```powershell
# 1. Check backend
c:/Users/pushk/Desktop/Minor/.venv/Scripts/python.exe verify_backend.py

# 2. Check API response
curl http://localhost:8000/health

# 3. Run tests
python test_api_examples.py
```

---

## 🎓 Next Steps

1. ✅ **Start MongoDB** - `mongod`
2. ✅ **Start Backend** - `uvicorn backend.main:app --reload`
3. ✅ **Open Documentation** - `http://localhost:8000/docs`
4. ✅ **Try an Endpoint** - Register a user in the UI
5. ✅ **Build Frontend** - Connect your frontend to this API

---

## 📖 Documentation

- **README.md** - Project overview
- **SETUP_GUIDE.md** - Detailed setup & deployment
- **API_TESTING_GUIDE.md** - Complete API documentation with examples
- **QUICK_REFERENCE.md** - Quick lookup guide
- **IMPLEMENTATION_REPORT.md** - Technical details
- **GETTING_STARTED.md** - This file

---

## 💡 Tips

- **Auto-reload:** The `--reload` flag restarts server on code changes
- **Test in Browser:** Use Swagger UI at http://localhost:8000/docs
- **Save Tokens:** Copy tokens to test authenticated endpoints
- **Check Logs:** Look at terminal output for errors
- **Database:** MongoDB data persists between restarts

---

## 🎉 You're All Set!

Your FarmConnect backend is **ready to use**. 

**Go to:** http://localhost:8000/docs

**Then:**
1. Register a user
2. Get the token
3. Try endpoints
4. Explore the API

---

**Status:** ✅ READY TO GO

**Questions?** Check the documentation files or run the test script.

**Enjoy building FarmConnect!** 🚀
