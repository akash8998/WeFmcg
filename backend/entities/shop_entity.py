from pydantic import BaseModel, Field, EmailStr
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
    FMCG = "fmcg"
    WHOLESALE = "wholesale"
    RETAIL = "retail"
    OTHER = "other"

class ShopStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING_APPROVAL = "pending_approval"
    SUSPENDED = "suspended"

class FeedbackStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

class Shop(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    gst_number: str
    phone: str
    address: str
    city: str
    state: str
    pincode: str
    deals_with: List[str] = Field(default_factory=list)  # What products/services they deal with
    
    # Business Details
    category: ShopCategory
    owner_name: Optional[str] = None
    email: Optional[EmailStr] = None
    established_year: Optional[int] = None
    
    # Status and Approval
    status: ShopStatus = ShopStatus.PENDING_APPROVAL
    uploaded_by: str  # Admin user ID who uploaded this shop
    
    # Feedback System
    owner_feedback: Optional[str] = None  # Feedback from owner
    owner_approval: Optional[bool] = None  # Yes/No from owner
    feedback_status: FeedbackStatus = FeedbackStatus.PENDING
    feedback_given_at: Optional[datetime] = None
    feedback_by: Optional[str] = None  # Owner ID who gave feedback
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    approved_at: Optional[datetime] = None

class ShopCreate(BaseModel):
    name: str
    gst_number: str
    phone: str
    address: str
    city: str
    state: str
    pincode: str
    deals_with: List[str] = Field(default_factory=list)
    category: ShopCategory
    owner_name: Optional[str] = None
    email: Optional[EmailStr] = None
    established_year: Optional[int] = None

class ShopUpdate(BaseModel):
    name: Optional[str] = None
    gst_number: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    deals_with: Optional[List[str]] = None
    category: Optional[ShopCategory] = None
    owner_name: Optional[str] = None
    email: Optional[EmailStr] = None
    established_year: Optional[int] = None
    status: Optional[ShopStatus] = None

class ShopFeedback(BaseModel):
    feedback: str
    approval: bool  # True for Yes, False for No

class ShopResponse(BaseModel):
    id: str
    name: str
    gst_number: str
    phone: str
    address: str
    city: str
    state: str
    pincode: str
    deals_with: List[str]
    category: ShopCategory
    owner_name: Optional[str] = None
    email: Optional[EmailStr] = None
    established_year: Optional[int] = None
    status: ShopStatus
    uploaded_by: str
    uploaded_by_name: Optional[str] = None
    owner_feedback: Optional[str] = None
    owner_approval: Optional[bool] = None
    feedback_status: FeedbackStatus
    feedback_given_at: Optional[datetime] = None
    feedback_by: Optional[str] = None
    feedback_by_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    approved_at: Optional[datetime] = None