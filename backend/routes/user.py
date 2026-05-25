from datetime import datetime

from fastapi import APIRouter, HTTPException, status, Depends
from bson.objectid import ObjectId
from backend.database import get_database
from backend.models import UserRegister, UserLogin, UserResponse, UserUpdate, TokenResponse
from backend.auth import hash_password, verify_password, create_access_token, get_current_user

router = APIRouter(prefix="/api", tags=["users"])


def _serialize_user(user_doc: dict) -> UserResponse:
    return UserResponse(
        _id=str(user_doc["_id"]),
        name=user_doc["name"],
        phone=user_doc["phone"],
        role=user_doc["role"],
        location=user_doc["location"],
        state=user_doc["state"],
    )


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserRegister):
    """Register a new user"""
    db = get_database()

    try:
        phone_value = user_data.phone.strip()
        if not phone_value.isdigit() or len(phone_value) != 10:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Phone number must be exactly 10 digits"
            )

        existing_user = db.users.find_one({"phone": phone_value})
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Phone number already registered"
            )

        hashed_password = hash_password(user_data.password)
        if not hashed_password:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Password hashing failed"
            )

        user_doc = {
            "name": user_data.name.strip(),
            "phone": phone_value,
            "password": hashed_password,
            "role": user_data.role,
            "location": user_data.location.strip(),
            "state": user_data.state.strip(),
            "created_at": datetime.utcnow().isoformat(),
        }

        result = db.users.insert_one(user_doc)
        user_id = str(result.inserted_id)
        user_doc["_id"] = result.inserted_id

        access_token = create_access_token({"user_id": user_id})

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": _serialize_user(user_doc),
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    """Login user"""
    db = get_database()
    
    # Find user by phone
    user = db.users.find_one({"phone": credentials.phone})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid phone or password"
        )
    
    # Verify password
    if not verify_password(credentials.password, user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid phone or password"
        )
    
    # Create access token
    user_id = str(user["_id"])
    access_token = create_access_token({"user_id": user_id})
    
    user_response = UserResponse(
        _id=user_id,
        name=user["name"],
        phone=user["phone"],
        role=user["role"],
        location=user["location"],
        state=user["state"]
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user_response
    }

@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(current_user: dict = Depends(get_current_user)):
    """Get current user profile"""
    db = get_database()
    
    user_id = current_user["user_id"]
    user = db.users.find_one({"_id": ObjectId(user_id)})
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserResponse(
        _id=str(user["_id"]),
        name=user["name"],
        phone=user["phone"],
        role=user["role"],
        location=user["location"],
        state=user["state"]
    )

@router.put("/me", response_model=UserResponse)
async def update_user_profile(
    update_data: UserUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Update user profile"""
    db = get_database()
    
    user_id = current_user["user_id"]
    
    # Build update dictionary
    update_dict = {}
    if update_data.name:
        update_dict["name"] = update_data.name
    if update_data.location:
        update_dict["location"] = update_data.location
    if update_data.state:
        update_dict["state"] = update_data.state
    
    if not update_dict:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    # Update user
    result = db.users.find_one_and_update(
        {"_id": ObjectId(user_id)},
        {"$set": update_dict},
        return_document=True
    )
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserResponse(
        _id=str(result["_id"]),
        name=result["name"],
        phone=result["phone"],
        role=result["role"],
        location=result["location"],
        state=result["state"]
    )
