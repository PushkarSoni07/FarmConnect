from fastapi import APIRouter, HTTPException, status, Depends, UploadFile, File, Query
from bson.objectid import ObjectId
from datetime import datetime
import uuid
import os
from pathlib import Path
import aiofiles

from backend.database import get_database
from backend.models import ProductCreate, ProductResponse, ProductUpdate
from backend.auth import get_current_user

router = APIRouter(prefix="/api", tags=["products"])

UPLOAD_DIR = "backend/static/images"

@router.post("/products", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    product_data: ProductCreate,
    current_user: dict = Depends(get_current_user)
):
    """Create a new product (farmer only)"""
    db = get_database()
    user_id = current_user["user_id"]
    
    # Get user and verify farmer role
    user = db.users.find_one({"_id": ObjectId(user_id)})
    if not user or user["role"] != "farmer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only farmers can create products"
        )
    
    # Create product document
    product_doc = {
        "name": product_data.name,
        "description": product_data.description,
        "price_per_unit": product_data.price_per_unit,
        "unit": product_data.unit,
        "quantity_available": product_data.quantity_available,
        "category": product_data.category,
        "location": product_data.location,
        "state": product_data.state,
        "image_url": product_data.image_url,
        "farmer_id": user_id,
        "farmer_name": user["name"],
        "farmer_phone": user["phone"],
        "created_at": datetime.utcnow().isoformat()
    }
    
    result = db.products.insert_one(product_doc)
    product_id = str(result.inserted_id)
    
    return ProductResponse(
        _id=product_id,
        name=product_doc["name"],
        description=product_doc["description"],
        price_per_unit=product_doc["price_per_unit"],
        unit=product_doc["unit"],
        quantity_available=product_doc["quantity_available"],
        category=product_doc["category"],
        location=product_doc["location"],
        state=product_doc["state"],
        image_url=product_doc["image_url"],
        farmer_id=product_doc["farmer_id"],
        farmer_name=product_doc["farmer_name"],
        farmer_phone=product_doc["farmer_phone"],
        created_at=product_doc["created_at"]
    )

@router.post("/products/upload-image")
async def upload_product_image(image: UploadFile = File(...)):
    """Upload product image"""
    try:
        # Create upload directory if not exists
        Path(UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
        
        # Generate unique filename
        file_extension = image.filename.split(".")[-1]
        unique_filename = f"{uuid.uuid4()}.{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)
        
        # Save file
        async with aiofiles.open(file_path, "wb") as f:
            content = await image.read()
            await f.write(content)
        
        image_url = f"/static/images/{unique_filename}"
        return {"image_url": image_url}
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload image: {str(e)}"
        )


@router.get("/products")
async def get_products(
    category: str = Query(None),
    state: str = Query(None),
    search: str = Query(None),
    farmer_id: str = Query(None),
    min_price: float = Query(None),
    max_price: float = Query(None),
    limit: int = Query(50, ge=1, le=500)
):
    """Get products with filters"""
    try:
        db = get_database()

        query = {}

        if category:
            query["category"] = category

        if state:
            query["state"] = state

        if min_price is not None:
            query["price_per_unit"] = {"$gte": min_price}

        if max_price is not None:
            if "price_per_unit" not in query:
                query["price_per_unit"] = {}
            query["price_per_unit"]["$lte"] = max_price

        if farmer_id:
            query["farmer_id"] = farmer_id

        if search:
            query["$or"] = [
                {"name": {"$regex": search, "$options": "i"}},
                {"description": {"$regex": search, "$options": "i"}},
                {"category": {"$regex": search, "$options": "i"}},
            ]

        products = list(db.products.find(query).limit(limit))
        if not products:
            return []

        for product in products:
            if product.get("_id") is not None:
                product["_id"] = str(product["_id"])
            product["name"] = product.get("name") or ""
            product["description"] = product.get("description") or ""
            product["price_per_unit"] = float(product.get("price_per_unit") or 0)
            product["unit"] = product.get("unit") or "kg"
            product["quantity_available"] = float(product.get("quantity_available") or 0)
            product["category"] = product.get("category") or "other"
            product["location"] = product.get("location") or ""
            product["state"] = product.get("state") or ""
            product["image_url"] = product.get("image_url") or ""
            product["farmer_id"] = str(product.get("farmer_id") or "")
            product["farmer_name"] = product.get("farmer_name") or ""
            product["farmer_phone"] = product.get("farmer_phone") or ""
            created = product.get("created_at")
            if created is None:
                product["created_at"] = datetime.utcnow().isoformat()
            elif hasattr(created, "isoformat"):
                product["created_at"] = created.isoformat()
            else:
                product["created_at"] = str(created)

        return products

    except Exception as e:
        print(f"Products API Error: {e}")
        return []

@router.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(product_id: str):
    """Get single product"""
    db = get_database()
    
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
    
    return ProductResponse(
        _id=str(product["_id"]),
        name=product["name"],
        description=product["description"],
        price_per_unit=product["price_per_unit"],
        unit=product["unit"],
        quantity_available=product["quantity_available"],
        category=product["category"],
        location=product["location"],
        state=product["state"],
        image_url=product["image_url"],
        farmer_id=product["farmer_id"],
        farmer_name=product["farmer_name"],
        farmer_phone=product["farmer_phone"],
        created_at=product["created_at"]
    )

@router.put("/products/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: str,
    update_data: ProductUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Update product (owner farmer only)"""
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
    
    # Verify owner
    if product["farmer_id"] != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only product owner can update"
        )
    
    # Build update dictionary
    update_dict = {}
    if update_data.name:
        update_dict["name"] = update_data.name
    if update_data.description:
        update_dict["description"] = update_data.description
    if update_data.price_per_unit:
        update_dict["price_per_unit"] = update_data.price_per_unit
    if update_data.quantity_available is not None:
        update_dict["quantity_available"] = update_data.quantity_available
    if update_data.category:
        update_dict["category"] = update_data.category
    if update_data.location:
        update_dict["location"] = update_data.location
    if update_data.state:
        update_dict["state"] = update_data.state
    if update_data.image_url is not None:
        update_dict["image_url"] = update_data.image_url
    
    # Update product
    result = db.products.find_one_and_update(
        {"_id": ObjectId(product_id)},
        {"$set": update_dict},
        return_document=True
    )
    
    return ProductResponse(
        _id=str(result["_id"]),
        name=result["name"],
        description=result["description"],
        price_per_unit=result["price_per_unit"],
        unit=result["unit"],
        quantity_available=result["quantity_available"],
        category=result["category"],
        location=result["location"],
        state=result["state"],
        image_url=result["image_url"],
        farmer_id=result["farmer_id"],
        farmer_name=result["farmer_name"],
        farmer_phone=result["farmer_phone"],
        created_at=result["created_at"]
    )

@router.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Delete product (owner farmer only)"""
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
    
    # Verify owner
    if product["farmer_id"] != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only product owner can delete"
        )
    
    # Delete product
    db.products.delete_one({"_id": ObjectId(product_id)})


