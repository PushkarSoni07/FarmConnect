from fastapi import APIRouter, HTTPException, status, Depends
from bson.objectid import ObjectId
from datetime import datetime

from backend.database import get_database
from backend.models import NegotiationCreate, NegotiationResponse, OrderCreate
from backend.auth import get_current_user

router = APIRouter(prefix="/api", tags=["negotiations"])

@router.post("/negotiate", response_model=NegotiationResponse, status_code=status.HTTP_201_CREATED)
async def create_negotiation(
    negotiation_data: NegotiationCreate,
    current_user: dict = Depends(get_current_user)
):
    """Create price negotiation (buyer only)"""
    db = get_database()
    buyer_id = current_user["user_id"]
    
    # Get buyer
    buyer = db.users.find_one({"_id": ObjectId(buyer_id)})
    if not buyer or buyer["role"] != "buyer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only buyers can create negotiations"
        )
    
    # Get product
    try:
        product = db.products.find_one({"_id": ObjectId(negotiation_data.product_id)})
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
    
    # Check for existing active negotiation
    existing = db.negotiations.find_one({
        "product_id": negotiation_data.product_id,
        "buyer_id": buyer_id,
        "status": "pending"
    })
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already have an active negotiation for this product"
        )
    
    # Create negotiation document
    negotiation_doc = {
        "buyer_id": buyer_id,
        "buyer_name": buyer["name"],
        "farmer_id": product["farmer_id"],
        "product_id": negotiation_data.product_id,
        "product_name": product["name"],
        "offered_price": negotiation_data.offered_price,
        "message": negotiation_data.message,
        "status": "pending",
        "created_at": datetime.utcnow().isoformat()
    }
    
    result = db.negotiations.insert_one(negotiation_doc)
    negotiation_id = str(result.inserted_id)
    
    return NegotiationResponse(
        _id=negotiation_id,
        buyer_id=negotiation_doc["buyer_id"],
        buyer_name=negotiation_doc["buyer_name"],
        farmer_id=negotiation_doc["farmer_id"],
        product_id=negotiation_doc["product_id"],
        product_name=negotiation_doc["product_name"],
        offered_price=negotiation_doc["offered_price"],
        status=negotiation_doc["status"],
        created_at=negotiation_doc["created_at"]
    )

@router.get("/negotiate/my", response_model=list[NegotiationResponse])
async def get_farmer_negotiations(current_user: dict = Depends(get_current_user)):
    """Get all negotiations where farmer_id = current user id (for farmer dashboard)."""
    db = get_database()
    user_id = current_user["user_id"]

    # Verify user is a farmer
    user = db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if user["role"] != "farmer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only farmers can access this endpoint",
        )

    # Get all negotiations where this user is the farmer
    negotiations = list(db.negotiations.find({"farmer_id": user_id}))

    return [
        NegotiationResponse(
            _id=str(neg["_id"]),
            buyer_id=neg["buyer_id"],
            buyer_name=neg["buyer_name"],
            farmer_id=neg["farmer_id"],
            product_id=neg["product_id"],
            product_name=neg["product_name"],
            offered_price=neg["offered_price"],
            status=neg["status"],
            created_at=neg["created_at"],
        )
        for neg in negotiations
    ]


@router.get("/negotiate", response_model=list[NegotiationResponse])
async def list_my_negotiations(current_user: dict = Depends(get_current_user)):
    """List negotiations for the current user (farmer: incoming, buyer: own offers)."""
    db = get_database()
    user_id = current_user["user_id"]

    user = db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if user["role"] == "farmer":
        negotiations = list(db.negotiations.find({"farmer_id": user_id}))
    else:
        negotiations = list(db.negotiations.find({"buyer_id": user_id}))

    return [
        NegotiationResponse(
            _id=str(neg["_id"]),
            buyer_id=neg["buyer_id"],
            buyer_name=neg["buyer_name"],
            farmer_id=neg["farmer_id"],
            product_id=neg["product_id"],
            product_name=neg["product_name"],
            offered_price=neg["offered_price"],
            status=neg["status"],
            created_at=neg["created_at"],
        )
        for neg in negotiations
    ]


@router.get("/negotiate/product/{product_id}", response_model=list[NegotiationResponse])
async def get_negotiations(
    product_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get negotiations for a product"""
    db = get_database()
    user_id = current_user["user_id"]
    
    # Get product
    try:
        product = db.products.find_one({"_id": ObjectId(product_id)})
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
    
    # Get user role
    user = db.users.find_one({"_id": ObjectId(user_id)})
    
    if user["role"] == "farmer":
        # Farmer can see all negotiations for their product
        if product["farmer_id"] != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only see negotiations for your products"
            )
        negotiations = list(db.negotiations.find({"product_id": product_id}))
    else:
        # Buyer can only see their own negotiations
        negotiations = list(db.negotiations.find({
            "product_id": product_id,
            "buyer_id": user_id
        }))
    
    return [
        NegotiationResponse(
            _id=str(neg["_id"]),
            buyer_id=neg["buyer_id"],
            buyer_name=neg["buyer_name"],
            farmer_id=neg["farmer_id"],
            product_id=neg["product_id"],
            product_name=neg["product_name"],
            offered_price=neg["offered_price"],
            status=neg["status"],
            created_at=neg["created_at"]
        )
        for neg in negotiations
    ]

@router.put("/negotiate/{offer_id}", response_model=NegotiationResponse)
async def respond_to_negotiation(
    offer_id: str,
    status_update: dict,
    current_user: dict = Depends(get_current_user)
):
    """Accept or reject negotiation (farmer only)"""
    db = get_database()
    user_id = current_user["user_id"]
    
    # Validate status
    if status_update.get("status") not in ["accepted", "rejected"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Status must be 'accepted' or 'rejected'"
        )
    
    try:
        negotiation = db.negotiations.find_one({"_id": ObjectId(offer_id)})
    except:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Negotiation not found"
        )
    
    if not negotiation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Negotiation not found"
        )
    
    # Verify farmer
    if negotiation["farmer_id"] != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only farmer can respond to negotiation"
        )
    
    new_status = status_update.get("status")
    
    # Update negotiation status
    result = db.negotiations.find_one_and_update(
        {"_id": ObjectId(offer_id)},
        {"$set": {"status": new_status}},
        return_document=True
    )
    
    # If accepted, create order with negotiated price
    if new_status == "accepted":
        # Get product
        product = db.products.find_one({"_id": ObjectId(negotiation["product_id"])})
        
        if product and negotiation["offered_price"] > 0:
            # Create order with negotiated price
            buyer = db.users.find_one({"_id": ObjectId(negotiation["buyer_id"])})
            
            # Assume quantity = 1 unit or use offered price as total
            order_doc = {
                "buyer_id": negotiation["buyer_id"],
                "buyer_name": buyer["name"],
                "farmer_id": negotiation["farmer_id"],
                "farmer_name": product["farmer_name"],
                "product_id": negotiation["product_id"],
                "product_name": product["name"],
                "unit": product["unit"],
                "quantity": 1,
                "total_price": negotiation["offered_price"],
                "status": "pending",
                "created_at": datetime.utcnow().isoformat()
            }
            
            db.orders.insert_one(order_doc)
            
            # Reduce product quantity
            new_quantity = product["quantity_available"] - 1
            if new_quantity < 0:
                new_quantity = 0
            db.products.update_one(
                {"_id": ObjectId(negotiation["product_id"])},
                {"$set": {"quantity_available": new_quantity}}
            )
    
    return NegotiationResponse(
        _id=str(result["_id"]),
        buyer_id=result["buyer_id"],
        buyer_name=result["buyer_name"],
        farmer_id=result["farmer_id"],
        product_id=result["product_id"],
        product_name=result["product_name"],
        offered_price=result["offered_price"],
        status=result["status"],
        created_at=result["created_at"]
    )
