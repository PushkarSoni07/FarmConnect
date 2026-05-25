from pymongo import MongoClient
from pymongo.errors import PyMongoError, ServerSelectionTimeoutError
import sys

# Force UTF-8 encoding for stdout/stderr to prevent UnicodeEncodeError on Windows
if sys.platform.startswith('win'):
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

MONGODB_URL = "mongodb://localhost:27017"
DATABASE_NAME = "farmconnect"

client = None
db = None

def connect_to_mongo():
    global client, db
    try:
        client = MongoClient(MONGODB_URL, serverSelectionTimeoutMS=5000)
        db = client[DATABASE_NAME]
        client.admin.command("ping")
        print("✓ Connected to MongoDB successfully")
        
        create_indexes()
        return db
    except ServerSelectionTimeoutError as e:
        print(f"✗ Failed to connect to MongoDB: {e}")
        raise
    except PyMongoError as e:
        print(f"✗ MongoDB connection error: {e}")
        raise

def close_mongo_connection():
    global client
    if client:
        client.close()
        print("✓ Disconnected from MongoDB")

def create_indexes():
    """Create necessary database indexes"""
    try:
        db.users.create_index("phone", unique=True)
        db.products.create_index("category")
        db.products.create_index("farmer_id")
        db.products.create_index([("name", "text"), ("description", "text")])
        print("✓ Indexes created successfully")
    except Exception as e:
        print(f"⚠ Index creation warning: {e}")

def get_database():
    """Get database instance"""
    if db is None:
        connect_to_mongo()
    return db
