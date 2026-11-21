from pydantic import BaseModel,EmailStr
from src.db.models import UserRole,OrderStatus
from uuid import UUID
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: UserRole = UserRole.CUSTOMER

class UserResponse(BaseModel):
    id:UUID
    email: EmailStr
    role: UserRole

class Token(BaseModel):
    access_token: str
    token_type: str

class OrderRequest(BaseModel):
    pickup_address : str
    dropoff_address : str

class OrderResponse(BaseModel):
    id:UUID
    customer_id: UUID
    driver_id: UUID | None
    pickup_address: str
    dropoff_address: str
    status: OrderStatus
    created_at: datetime

    class  Config:
        from_attributes = True