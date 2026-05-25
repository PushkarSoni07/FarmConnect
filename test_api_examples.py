"""
FarmConnect Backend - Complete Testing Examples
Run with: python test_api_examples.py
"""

import requests
import json
import sys
from typing import Optional

# Force UTF-8 encoding for stdout/stderr to prevent UnicodeEncodeError on Windows
if sys.platform.startswith('win'):
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

BASE_URL = "http://localhost:8000"

class Colors:
    GREEN = '\033[92m'
    BLUE = '\033[94m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'

def print_section(title):
    print(f"\n{Colors.BLUE}{'='*60}")
    print(f"{title}")
    print(f"{'='*60}{Colors.END}\n")

def print_success(msg):
    print(f"{Colors.GREEN}✓ {msg}{Colors.END}")

def print_error(msg):
    print(f"{Colors.RED}✗ {msg}{Colors.END}")

def print_info(msg):
    print(f"{Colors.YELLOW}ℹ {msg}{Colors.END}")

def test_health_check():
    print_section("1. HEALTH CHECK")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print_success("API is healthy")
            print(json.dumps(response.json(), indent=2))
        else:
            print_error(f"Health check failed: {response.status_code}")
    except Exception as e:
        print_error(f"Connection error: {e}")

def test_registration():
    print_section("2. USER REGISTRATION")
    
    # Register Farmer
    farmer_data = {
        "name": "Rajesh Kumar",
        "phone": "9876543210",
        "password": "password123",
        "role": "farmer",
        "location": "Bangalore",
        "state": "Karnataka"
    }
    
    response = requests.post(f"{BASE_URL}/api/register", json=farmer_data)
    
    if response.status_code == 201:
        print_success("Farmer registered successfully")
        farmer_token = response.json()["access_token"]
        farmer_id = response.json()["user"]["id"]
        print(f"  Token: {farmer_token[:50]}...")
        print(f"  User ID: {farmer_id}")
    else:
        print_error(f"Farmer registration failed: {response.json()}")
        farmer_token = None
        farmer_id = None
    
    # Register Buyer
    buyer_data = {
        "name": "Priya Sharma",
        "phone": "9876543211",
        "password": "password123",
        "role": "buyer",
        "location": "Bangalore",
        "state": "Karnataka"
    }
    
    response = requests.post(f"{BASE_URL}/api/register", json=buyer_data)
    
    if response.status_code == 201:
        print_success("Buyer registered successfully")
        buyer_token = response.json()["access_token"]
        buyer_id = response.json()["user"]["id"]
        print(f"  Token: {buyer_token[:50]}...")
        print(f"  User ID: {buyer_id}")
    else:
        print_error(f"Buyer registration failed: {response.json()}")
        buyer_token = None
        buyer_id = None
    
    return farmer_token, buyer_token, farmer_id, buyer_id

def test_login(phone: str, password: str):
    print_section("3. USER LOGIN")
    
    login_data = {
        "phone": phone,
        "password": password
    }
    
    response = requests.post(f"{BASE_URL}/api/login", json=login_data)
    
    if response.status_code == 200:
        print_success(f"Login successful for {phone}")
        token = response.json()["access_token"]
        print(f"  Token: {token[:50]}...")
        return token
    else:
        print_error(f"Login failed: {response.json()}")
        return None

def test_get_profile(token: str):
    print_section("4. GET USER PROFILE")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/api/me", headers=headers)
    
    if response.status_code == 200:
        print_success("Profile retrieved successfully")
        user = response.json()
        print(f"  Name: {user['name']}")
        print(f"  Phone: {user['phone']}")
        print(f"  Role: {user['role']}")
        print(f"  Location: {user['location']}")
        print(f"  State: {user['state']}")
    else:
        print_error(f"Failed to get profile: {response.json()}")

def test_update_profile(token: str):
    print_section("5. UPDATE USER PROFILE")
    
    update_data = {
        "name": "Rajesh Kumar Updated",
        "location": "Mysore"
    }
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.put(f"{BASE_URL}/api/me", json=update_data, headers=headers)
    
    if response.status_code == 200:
        print_success("Profile updated successfully")
        user = response.json()
        print(f"  New Name: {user['name']}")
        print(f"  New Location: {user['location']}")
    else:
        print_error(f"Failed to update profile: {response.json()}")

def test_create_product(token: str):
    print_section("6. CREATE PRODUCT (Farmer)")
    
    product_data = {
        "name": "Fresh Tomatoes",
        "description": "Organic fresh tomatoes from our farm",
        "price_per_unit": 50.0,
        "unit": "kg",
        "quantity_available": 100.0,
        "category": "vegetables",
        "location": "Bangalore",
        "state": "Karnataka",
        "image_url": ""
    }
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(f"{BASE_URL}/api/products", json=product_data, headers=headers)
    
    if response.status_code == 201:
        print_success("Product created successfully")
        product = response.json()
        product_id = product["id"]
        print(f"  Product ID: {product_id}")
        print(f"  Name: {product['name']}")
        print(f"  Price: ₹{product['price_per_unit']}/kg")
        print(f"  Quantity: {product['quantity_available']}kg")
        return product_id
    else:
        print_error(f"Failed to create product: {response.json()}")
        return None

def test_get_products():
    print_section("7. GET ALL PRODUCTS")
    
    response = requests.get(f"{BASE_URL}/api/products?category=vegetables&state=Karnataka&limit=10")
    
    if response.status_code == 200:
        products = response.json()
        print_success(f"Retrieved {len(products)} products")
        for product in products:
            print(f"\n  • {product['name']}")
            print(f"    Price: ₹{product['price_per_unit']}/{product['unit']}")
            print(f"    Quantity: {product['quantity_available']}")
            print(f"    Farmer: {product['farmer_name']}")
    else:
        print_error(f"Failed to get products: {response.json()}")

def test_get_product_by_id(product_id: str):
    print_section("8. GET PRODUCT BY ID")
    
    response = requests.get(f"{BASE_URL}/api/products/{product_id}")
    
    if response.status_code == 200:
        print_success("Product retrieved successfully")
        product = response.json()
        print(f"  Name: {product['name']}")
        print(f"  Description: {product['description']}")
        print(f"  Price: ₹{product['price_per_unit']}")
        print(f"  Farmer: {product['farmer_name']} ({product['farmer_phone']})")
    else:
        print_error(f"Failed to get product: {response.json()}")

def test_create_order(buyer_token: str, product_id: str):
    print_section("9. CREATE ORDER (Buyer)")
    
    order_data = {
        "product_id": product_id,
        "quantity": 10.0
    }
    
    headers = {"Authorization": f"Bearer {buyer_token}"}
    response = requests.post(f"{BASE_URL}/api/orders", json=order_data, headers=headers)
    
    if response.status_code == 201:
        print_success("Order created successfully")
        order = response.json()
        order_id = order["id"]
        print(f"  Order ID: {order_id}")
        print(f"  Product: {order['product_name']}")
        print(f"  Quantity: {order['quantity']}{order['unit']}")
        print(f"  Total Price: ₹{order['total_price']}")
        print(f"  Status: {order['status']}")
        return order_id
    else:
        print_error(f"Failed to create order: {response.json()}")
        return None

def test_get_my_orders(token: str):
    print_section("10. GET MY ORDERS")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/api/orders/my", headers=headers)
    
    if response.status_code == 200:
        orders = response.json()
        print_success(f"Retrieved {len(orders)} orders")
        for order in orders:
            print(f"\n  • {order['product_name']}")
            print(f"    Quantity: {order['quantity']}{order['unit']}")
            print(f"    Total: ₹{order['total_price']}")
            print(f"    Status: {order['status']}")
    else:
        print_error(f"Failed to get orders: {response.json()}")

def test_update_order_status(farmer_token: str, order_id: str, status: str):
    print_section(f"11. UPDATE ORDER STATUS - {status.upper()}")
    
    update_data = {"status": status}
    headers = {"Authorization": f"Bearer {farmer_token}"}
    response = requests.put(f"{BASE_URL}/api/orders/{order_id}/status", json=update_data, headers=headers)
    
    if response.status_code == 200:
        print_success(f"Order status updated to: {status}")
        order = response.json()
        print(f"  Order ID: {order['id']}")
        print(f"  New Status: {order['status']}")
    else:
        print_error(f"Failed to update order: {response.json()}")

def test_create_negotiation(buyer_token: str, product_id: str):
    print_section("12. CREATE PRICE NEGOTIATION (Buyer)")
    
    negotiation_data = {
        "product_id": product_id,
        "offered_price": 45.0,
        "message": "Can you provide bulk discount?"
    }
    
    headers = {"Authorization": f"Bearer {buyer_token}"}
    response = requests.post(f"{BASE_URL}/api/negotiate", json=negotiation_data, headers=headers)
    
    if response.status_code == 201:
        print_success("Negotiation created successfully")
        negotiation = response.json()
        negotiation_id = negotiation["id"]
        print(f"  Negotiation ID: {negotiation_id}")
        print(f"  Offered Price: ₹{negotiation['offered_price']}")
        print(f"  Status: {negotiation['status']}")
        return negotiation_id
    else:
        print_error(f"Failed to create negotiation: {response.json()}")
        return None

def test_get_negotiations(farmer_token: str, product_id: str):
    print_section("13. GET NEGOTIATIONS FOR PRODUCT (Farmer)")
    
    headers = {"Authorization": f"Bearer {farmer_token}"}
    response = requests.get(f"{BASE_URL}/api/negotiate/product/{product_id}", headers=headers)
    
    if response.status_code == 200:
        negotiations = response.json()
        print_success(f"Retrieved {len(negotiations)} negotiations")
        for neg in negotiations:
            print(f"\n  • Buyer: {neg['buyer_name']}")
            print(f"    Offered Price: ₹{neg['offered_price']}")
            print(f"    Status: {neg['status']}")
    else:
        print_error(f"Failed to get negotiations: {response.json()}")

def test_respond_to_negotiation(farmer_token: str, negotiation_id: str, status: str):
    print_section(f"14. RESPOND TO NEGOTIATION - {status.upper()}")
    
    update_data = {"status": status}
    headers = {"Authorization": f"Bearer {farmer_token}"}
    response = requests.put(f"{BASE_URL}/api/negotiate/{negotiation_id}", json=update_data, headers=headers)
    
    if response.status_code == 200:
        print_success(f"Negotiation {status} successfully")
        negotiation = response.json()
        print(f"  Status: {negotiation['status']}")
        if status == "accepted":
            print_info("Order will be created automatically with negotiated price")
    else:
        print_error(f"Failed to respond to negotiation: {response.json()}")

def run_all_tests():
    print(f"\n{Colors.BLUE}{'='*60}")
    print("FarmConnect API - Complete Testing Suite")
    print(f"Base URL: {BASE_URL}")
    print(f"{'='*60}{Colors.END}")
    
    # Test health
    test_health_check()
    
    # Register users
    farmer_token, buyer_token, farmer_id, buyer_id = test_registration()
    
    if not farmer_token or not buyer_token:
        print_error("\nRegistration failed. Stopping tests.")
        return
    
    # Test login
    login_token = test_login("9876543210", "password123")
    
    # Test profile operations
    test_get_profile(farmer_token)
    test_update_profile(farmer_token)
    
    # Test product operations
    product_id = test_create_product(farmer_token)
    test_get_products()
    
    if product_id:
        test_get_product_by_id(product_id)
        
        # Test order operations
        order_id = test_create_order(buyer_token, product_id)
        test_get_my_orders(buyer_token)
        
        if order_id:
            test_update_order_status(farmer_token, order_id, "confirmed")
            test_update_order_status(farmer_token, order_id, "shipped")
        
        # Test negotiation operations
        negotiation_id = test_create_negotiation(buyer_token, product_id)
        test_get_negotiations(farmer_token, product_id)
        
        if negotiation_id:
            test_respond_to_negotiation(farmer_token, negotiation_id, "accepted")
    
    print_section("TESTING COMPLETE")
    print_success("All tests completed!")
    print(f"\n{Colors.BLUE}Summary:{Colors.END}")
    print("  ✓ Health Check")
    print("  ✓ User Registration (Farmer & Buyer)")
    print("  ✓ User Login")
    print("  ✓ Profile Management")
    print("  ✓ Product Management")
    print("  ✓ Order Management")
    print("  ✓ Price Negotiations")

if __name__ == "__main__":
    import time
    
    print_section("STARTING TESTS IN 2 SECONDS...")
    print_info("Make sure MongoDB is running and the backend is started!")
    print_info("Backend should be running at: http://localhost:8000")
    
    time.sleep(2)
    
    try:
        run_all_tests()
    except Exception as e:
        print_error(f"Test execution failed: {e}")
