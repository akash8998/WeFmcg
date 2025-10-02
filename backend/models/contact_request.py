from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum
import uuid

class RequestStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"

class ContactRequest(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    company_id: str  # User ID of company making the request
    owner_id: str    # User ID of owner being requested
    status: RequestStatus = RequestStatus.PENDING
    message: Optional[str] = None
    purpose: str  # Reason for contact request
    urgency: Optional[str] = None  # low, medium, high
    
    # Response from owner
    owner_response: Optional[str] = None
    contact_details_shared: Optional[dict] = None  # What details were shared
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    responded_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    
class ContactRequestCreate(BaseModel):
    owner_id: str
    message: Optional[str] = None
    purpose: str
    urgency: Optional[str] = "medium"

class ContactRequestResponse(BaseModel):
    status: RequestStatus
    owner_response: Optional[str] = None

class ContactRequestDetail(BaseModel):
    id: str
    company_id: str
    company_name: Optional[str] = None
    company_email: Optional[str] = None
    owner_id: str
    owner_name: Optional[str] = None
    status: RequestStatus
    message: Optional[str] = None
    purpose: str
    urgency: Optional[str] = None
    owner_response: Optional[str] = None
    contact_details_shared: Optional[dict] = None
    created_at: datetime
    responded_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None