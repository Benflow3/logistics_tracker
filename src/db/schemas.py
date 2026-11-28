from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from src.db.models import OrderStatus, UserRole


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: UserRole = UserRole.CUSTOMER


class UserResponse(BaseModel):
    id: UUID
    email: EmailStr
    role: UserRole


class Token(BaseModel):
    access_token: str
    token_type: str


class OrderRequest(BaseModel):
    pickup_address: str
    dropoff_address: str


class OrderResponse(BaseModel):
    id: UUID
    customer_id: UUID
    driver_id: UUID | None
    pickup_address: str
    dropoff_address: str
    status: OrderStatus
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class LocationUpdate(BaseModel):
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
