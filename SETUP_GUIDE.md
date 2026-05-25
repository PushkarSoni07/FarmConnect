# FarmConnect Backend - Setup Guide

## System Requirements

- **Python:** 3.8+
- **MongoDB:** 4.4+
- **Operating System:** Windows, macOS, or Linux
- **RAM:** 2GB minimum
- **Disk Space:** 500MB

---

## Installation Steps

### 1. Clone/Download Project

Navigate to your project directory:
```bash
cd c:\Users\pushk\Desktop\Minor
```

### 2. Create Virtual Environment (Recommended)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Verify Installation

```bash
pip list
```

You should see:
- fastapi==0.110.0
- uvicorn==0.29.0
- pymongo==4.6.1
- python-jose
- passlib
- pydantic==2.6.4
- And others...

---

## MongoDB Setup

### Windows

#### Option 1: MongoDB Community Edition

1. Download from https://www.mongodb.com/try/download/community
2. Run installer
3. Choose "Install as a Service"
4. MongoDB starts automatically

#### Option 2: Using MongoDB Atlas (Cloud)

1. Go to https://www.mongodb.com/cloud/atlas
2. Create account
3. Create cluster
4. Get connection string
5. Update in `backend/database.py`:
   ```python
   MONGODB_URL = "mongodb+srv://username:password@cluster.mongodb.net/?retryWrites=true&w=majority"
   ```

#### Verify MongoDB is Running

```bash
mongo --version
# or for newer versions
mongosh --version
```

---

## Running the Backend

### Start the Server

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
✓ Connected to MongoDB successfully
✓ Indexes created successfully
✓ Application started
```

### Access APIs

- **Interactive Docs (Swagger UI):** http://localhost:8000/docs
- **Alternative Docs (ReDoc):** http://localhost:8000/redoc
- **OpenAPI JSON:** http://localhost:8000/openapi.json
- **Health Check:** http://localhost:8000/health

---

## Project Structure

```
c:\Users\pushk\Desktop\Minor/
├── backend/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app setup
│   ├── database.py             # MongoDB connection
│   ├── models.py               # Pydantic models
│   ├── auth.py                 # JWT authentication
│   ├── static/
│   │   └── images/            # Uploaded images
│   └── routes/
│       ├── __init__.py
│       ├── user.py             # User endpoints
│       ├── product.py          # Product endpoints
│       ├── order.py            # Order endpoints
│       └── negotiation.py      # Negotiation endpoints
├── requirements.txt            # Python dependencies
├── API_TESTING_GUIDE.md        # Testing documentation
├── SETUP_GUIDE.md              # This file
└── README.md                   # Project overview
```

---

## Environment Configuration

### Optional: Create .env File

Create `backend/.env`:
```
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=farmconnect
SECRET_KEY=farmconnect-secret-2024
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_DAYS=7
```

---

## Database Initialization

On first run, the backend automatically:

1. ✓ Connects to MongoDB
2. ✓ Creates `farmconnect` database
3. ✓ Creates collections:
   - `users`
   - `products`
   - `orders`
   - `negotiations`
4. ✓ Creates indexes for:
   - `users.phone` (unique)
   - `products.category`
   - `products.farmer_id`
   - `products.name` and `products.description` (text search)

---

## Testing the API

### Using curl

```bash
# Health check
curl http://localhost:8000/health

# Register farmer
curl -X POST http://localhost:8000/api/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Rajesh Kumar",
    "phone": "9876543210",
    "password": "password123",
    "role": "farmer",
    "location": "Bangalore",
    "state": "Karnataka"
  }'

# Login
curl -X POST http://localhost:8000/api/login \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "9876543210",
    "password": "password123"
  }'
```

### Using Python Requests

```python
import requests

BASE_URL = "http://localhost:8000"

# Register
response = requests.post(
    f"{BASE_URL}/api/register",
    json={
        "name": "Rajesh Kumar",
        "phone": "9876543210",
        "password": "password123",
        "role": "farmer",
        "location": "Bangalore",
        "state": "Karnataka"
    }
)
print(response.json())

# Login
response = requests.post(
    f"{BASE_URL}/api/login",
    json={"phone": "9876543210", "password": "password123"}
)
token = response.json()["access_token"]

# Get current user
response = requests.get(
    f"{BASE_URL}/api/me",
    headers={"Authorization": f"Bearer {token}"}
)
print(response.json())
```

### Using Postman

See `API_TESTING_GUIDE.md` for complete Postman collection.

---

## Troubleshooting

### Issue: "Cannot connect to MongoDB"

**Solution:**
1. Verify MongoDB is running:
   ```bash
   mongosh
   ```
2. Check connection string in `backend/database.py`
3. Ensure MongoDB service is started

### Issue: "Port 8000 already in use"

**Solution:**
```bash
# Use different port
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8001
```

### Issue: "ModuleNotFoundError"

**Solution:**
1. Verify virtual environment is activated
2. Reinstall dependencies:
   ```bash
   pip install -r requirements.txt --force-reinstall
   ```

### Issue: "CORS errors in frontend"

**Solution:**
CORS is already enabled for all origins in `backend/main.py`. No action needed.

### Issue: "Image upload not working"

**Solution:**
1. Verify `backend/static/images/` directory exists
2. Check file permissions on the directory
3. Ensure disk space available

---

## Production Deployment

### Prerequisites

- Cloud server (AWS, GCP, Azure, etc.)
- MongoDB Atlas cluster (recommended)
- Python 3.8+

### Steps

#### 1. Create Production Environment

```bash
python -m venv prod_venv
source prod_venv/bin/activate  # or prod_venv\Scripts\activate on Windows
pip install -r requirements.txt
```

#### 2. Configure for Production

Update `backend/database.py`:
```python
MONGODB_URL = "your_mongodb_atlas_url"
```

#### 3. Run with Gunicorn

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 backend.main:app
```

#### 4. Use Supervisor or Systemd

**Systemd (Linux):**
Create `/etc/systemd/system/farmconnect.service`:
```ini
[Unit]
Description=FarmConnect Backend
After=network.target

[Service]
User=www-data
WorkingDirectory=/path/to/farmconnect
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/gunicorn -w 4 -b 0.0.0.0:8000 backend.main:app

[Install]
WantedBy=multi-user.target
```

Start service:
```bash
sudo systemctl start farmconnect
sudo systemctl enable farmconnect
```

---

## Performance Optimization

### Database Optimization

```python
# Add connection pooling
from pymongo import MongoClient

client = MongoClient(
    "mongodb://localhost:27017",
    maxPoolSize=50,
    minPoolSize=10
)
```

### Caching

Add Redis caching for frequently accessed products:
```bash
pip install redis
```

### Rate Limiting

Add rate limiting:
```bash
pip install slowapi
```

---

## Security Checklist

- ✓ JWT authentication enabled
- ✓ Password hashing with bcrypt
- ✓ CORS configured
- ✓ MongoDB indexes for security
- ✓ Role-based access control
- ✓ Input validation with Pydantic
- ✓ Error messages don't leak sensitive info

For production:
- [ ] Update SECRET_KEY to random value
- [ ] Use HTTPS/SSL
- [ ] Enable MongoDB authentication
- [ ] Use environment variables
- [ ] Implement rate limiting
- [ ] Add logging and monitoring
- [ ] Regular backups

---

## Maintenance

### Regular Tasks

1. **Monitor logs:**
   ```bash
   # Enable logging in backend/main.py
   ```

2. **Database maintenance:**
   ```bash
   # Connect to MongoDB
   mongosh
   # db.adminCommand({ compact: "users" })
   ```

3. **Backup database:**
   ```bash
   mongodump --out /path/to/backup
   ```

4. **Clean up old files:**
   ```bash
   # Remove old uploaded images
   ```

---

## Support

For issues or questions:
1. Check `API_TESTING_GUIDE.md`
2. Review error messages in console
3. Check MongoDB connection
4. Verify all dependencies installed

---

## Version Information

- **FastAPI:** 0.110.0
- **Python:** 3.8+
- **MongoDB:** 4.4+
- **Pydantic:** 2.6.4
- **PyMongo:** 4.6.1
