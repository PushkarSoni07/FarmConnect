from pydantic import BaseModel, Field
from typing import Literal, Optional
from datetime import datetime

# ===================== USER MODELS =====================

class UserRegister(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    phone: str = Field(..., min_length=10, max_length=15)
    password: str = Field(..., min_length=6)
    role: Literal["farmer", "buyer"]
    location: str = Field(..., min_length=2)
    state: str = Field(..., min_length=2)

class UserLogin(BaseModel):
    phone: str
    password: str

class UserResponse(BaseModel):
    id: str = Field(alias="_id")
    name: str
    phone: str
    role: str
    location: str
    state: str

    class Config:
        populate_by_name = True

class UserUpdate(BaseModel):
    name: Optional[str] = None
    location: Optional[str] = None
    state: Optional[str] = None

# ===================== PRODUCT MODELS =====================

class ProductCreate(BaseModel):
    name: str = Field(..., min_length=2)
    description: str = Field(..., min_length=5)
    price_per_unit: float = Field(..., gt=0)
    unit: Literal["kg", "dozen", "piece", "quintal", "litre"]
    quantity_available: float = Field(..., gt=0)
    category: Literal["vegetables", "fruits", "grains", "dairy", "spices", "other"]
    location: str = Field(..., min_length=2)
    state: str = Field(..., min_length=2)
    image_url: str = ""

class ProductResponse(BaseModel):
    id: str = Field(alias="_id")
    name: str
    description: str
    price_per_unit: float
    unit: str
    quantity_available: float
    category: str
    location: str
    state: str
    image_url: str
    farmer_id: str
    farmer_name: str
    farmer_phone: str
    created_at: str

    class Config:
        populate_by_name = True

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price_per_unit: Optional[float] = None
    quantity_available: Optional[float] = None
    category: Optional[str] = None
    location: Optional[str] = None
    state: Optional[str] = None
    image_url: Optional[str] = None

# ===================== ORDER MODELS =====================

class OrderCreate(BaseModel):
    product_id: str
    quantity: float = Field(..., gt=0)

class OrderResponse(BaseModel):
    id: str = Field(alias="_id")
    buyer_id: str
    buyer_name: str
    farmer_id: str
    farmer_name: str
    product_name: str
    unit: str
    quantity: float
    total_price: float
    status: str
    created_at: str

    class Config:
        populate_by_name = True

class OrderStatusUpdate(BaseModel):
    status: Literal["confirmed", "shipped", "delivered", "rejected"]

# ===================== NEGOTIATION MODELS =====================

class NegotiationCreate(BaseModel):
    product_id: str
    offered_price: float = Field(..., gt=0)
    message: str = ""

class NegotiationResponse(BaseModel):
    id: str = Field(alias="_id")
    buyer_id: str
    buyer_name: str
    farmer_id: str
    product_id: str
    product_name: str
    offered_price: float
    status: Literal["pending", "accepted", "rejected"]
    created_at: str

    class Config:
        populate_by_name = True

# ===================== AUTH MODELS =====================

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

class TokenData(BaseModel):
    user_id: str
