from fastapi import APIRouter, HTTPException, status, Depends
from bson.objectid import ObjectId
from datetime import datetime

from backend.database import get_database
from backend.models import OrderCreate, OrderResponse, OrderStatusUpdate
from backend.auth import get_current_user

router = APIRouter(prefix="/api", tags=["orders"])

@router.post("/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    order_data: OrderCreate,
    current_user: dict = Depends(get_current_user)
):
    """Create new order (buyer only)"""
    db = get_database()
    buyer_id = current_user["user_id"]
    
    # Get buyer
    buyer = db.users.find_one({"_id": ObjectId(buyer_id)})
    if not buyer or buyer["role"] != "buyer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only buyers can create orders"
        )
    
    # Get product
    try:
        product = db.products.find_one({"_id": ObjectId(order_data.product_id)})
    except:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Validate quantity
    if order_data.quantity > product["quantity_available"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Insufficient quantity available. Available: {product['quantity_available']}"
        )
    
    # Calculate total price
    total_price = product["price_per_unit"] * order_data.quantity
    
    # Create order document
    order_doc = {
        "buyer_id": buyer_id,
        "buyer_name": buyer["name"],
        "farmer_id": product["farmer_id"],
        "farmer_name": product["farmer_name"],
        "product_id": order_data.product_id,
        "product_name": product["name"],
        "unit": product["unit"],
        "quantity": order_data.quantity,
        "total_price": total_price,
        "status": "pending",
        "created_at": datetime.utcnow().isoformat()
    }
    
    # Insert order
    result = db.orders.insert_one(order_doc)
    order_id = str(result.inserted_id)
    
    # Reduce product quantity
    new_quantity = product["quantity_available"] - order_data.quantity
    db.products.update_one(
        {"_id": ObjectId(order_data.product_id)},
        {"$set": {"quantity_available": new_quantity}}
    )
    
    return OrderResponse(
        _id=order_id,
        buyer_id=order_doc["buyer_id"],
        buyer_name=order_doc["buyer_name"],
        farmer_id=order_doc["farmer_id"],
        farmer_name=order_doc["farmer_name"],
        product_name=order_doc["product_name"],
        unit=order_doc["unit"],
        quantity=order_doc["quantity"],
        total_price=order_doc["total_price"],
        status=order_doc["status"],
        created_at=order_doc["created_at"]
    )

@router.get("/orders/my", response_model=list[OrderResponse])
async def get_my_orders(current_user: dict = Depends(get_current_user)):
    """Get my orders (buyer) or incoming orders (farmer)"""
    db = get_database()
    user_id = current_user["user_id"]
    
    # Get user role
    user = db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if user["role"] == "buyer":
        # Get buyer's orders
        orders = list(db.orders.find({"buyer_id": user_id}))
    else:
        # Get farmer's incoming orders
        orders = list(db.orders.find({"farmer_id": user_id}))
    
    return [
        OrderResponse(
            _id=str(order["_id"]),
            buyer_id=order["buyer_id"],
            buyer_name=order["buyer_name"],
            farmer_id=order["farmer_id"],
            farmer_name=order["farmer_name"],
            product_name=order["product_name"],
            unit=order["unit"],
            quantity=order["quantity"],
            total_price=order["total_price"],
            status=order["status"],
            created_at=order["created_at"]
        )
        for order in orders
    ]

@router.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get single order"""
    db = get_database()
    user_id = current_user["user_id"]
    
    try:
        order = db.orders.find_one({"_id": ObjectId(order_id)})
    except:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Verify user is involved in order
    if order["buyer_id"] != user_id and order["farmer_id"] != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this order"
        )
    
    return OrderResponse(
        _id=str(order["_id"]),
        buyer_id=order["buyer_id"],
        buyer_name=order["buyer_name"],
        farmer_id=order["farmer_id"],
        farmer_name=order["farmer_name"],
        product_name=order["product_name"],
        unit=order["unit"],
        quantity=order["quantity"],
        total_price=order["total_price"],
        status=order["status"],
        created_at=order["created_at"]
    )

@router.put("/orders/{order_id}/status", response_model=OrderResponse)
async def update_order_status(
    order_id: str,
    status_update: OrderStatusUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Update order status"""
    db = get_database()
    user_id = current_user["user_id"]
    
    try:
        order = db.orders.find_one({"_id": ObjectId(order_id)})
    except:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Validate permissions
    if status_update.status in ["confirmed", "shipped"]:
        # Only farmer can set these statuses
        if order["farmer_id"] != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only farmer can confirm or ship orders"
            )
    elif status_update.status == "delivered":
        # Only buyer can set delivered
        if order["buyer_id"] != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only buyer can mark order as delivered"
            )
    elif status_update.status == "rejected":
        if order["farmer_id"] != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only farmer can reject orders"
            )
    
    # Update order status
    result = db.orders.find_one_and_update(
        {"_id": ObjectId(order_id)},
        {"$set": {"status": status_update.status}},
        return_document=True
    )
    
    return OrderResponse(
        _id=str(result["_id"]),
        buyer_id=result["buyer_id"],
        buyer_name=result["buyer_name"],
        farmer_id=result["farmer_id"],
        farmer_name=result["farmer_name"],
        product_name=result["product_name"],
        unit=result["unit"],
        quantity=result["quantity"],
        total_price=result["total_price"],
        status=result["status"],
        created_at=result["created_at"]
    )
