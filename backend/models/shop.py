from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum
import uuid

class ShopCategory(str, Enum):
    GROCERY = "grocery"
    PHARMACY = "pharmacy"
    ELECTRONICS = "electronics"
    CLOTHING = "clothing"
    RESTAURANT = "restaurant"
    HARDWARE = "hardware"
    OTHER = "other"

class ShopStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"

class Shop(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    owner_id: str  # Reference to User with role=shop
    category: ShopCategory
    status: ShopStatus = ShopStatus.ACTIVE
    description: Optional[str] = None
    address: str
    city: str
    state: str
    pincode: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    phone: str
    email: Optional[str] = None
    license_number: str
    opening_hours: Optional[str] = None
    images: List[str] = Field(default_factory=list)
    supplier_ids: List[str] = Field(default_factory=list)  # Owner IDs supplying to this shop
    negative_feedback_count: int = 0
    total_feedback_count: int = 0
    average_rating: float = 0.0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class ShopCreate(BaseModel):
    name: str
    category: ShopCategory
    description: Optional[str] = None
    address: str
    city: str
    state: str
    pincode: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    phone: str
    email: Optional[str] = None
    license_number: str
    opening_hours: Optional[str] = None
    
class ShopUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[ShopCategory] = None
    description: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    license_number: Optional[str] = None
    opening_hours: Optional[str] = None
    status: Optional[ShopStatus] = None

class ShopResponse(BaseModel):
    id: str
    name: str
    owner_id: str
    owner_name: Optional[str] = None
    category: ShopCategory
    status: ShopStatus
    description: Optional[str] = None
    address: str
    city: str
    state: str
    pincode: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    phone: str
    email: Optional[str] = None
    license_number: str
    opening_hours: Optional[str] = None
    images: List[str] = Field(default_factory=list)
    negative_feedback_count: int = 0
    total_feedback_count: int = 0
    average_rating: float = 0.0
    created_at: datetime