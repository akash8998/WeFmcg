from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum
import uuid

class FeedbackType(str, Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"

class FeedbackStatus(str, Enum):
    ACTIVE = "active"
    RESOLVED = "resolved"
    DISPUTED = "disputed"

class Feedback(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    shop_id: str
    reviewer_id: str  # Owner who is giving feedback
    feedback_type: FeedbackType
    status: FeedbackStatus = FeedbackStatus.ACTIVE
    rating: Optional[int] = Field(None, ge=1, le=5)  # 1-5 star rating
    title: str
    description: Optional[str] = None
    images: list[str] = Field(default_factory=list)
    admin_notes: Optional[str] = None
    resolution_notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    resolved_at: Optional[datetime] = None

class FeedbackCreate(BaseModel):
    shop_id: str
    feedback_type: FeedbackType
    rating: Optional[int] = Field(None, ge=1, le=5)
    title: str
    description: Optional[str] = None
    images: list[str] = Field(default_factory=list)

class FeedbackUpdate(BaseModel):
    feedback_type: Optional[FeedbackType] = None
    status: Optional[FeedbackStatus] = None
    rating: Optional[int] = Field(None, ge=1, le=5)
    title: Optional[str] = None
    description: Optional[str] = None
    images: Optional[list[str]] = None
    admin_notes: Optional[str] = None
    resolution_notes: Optional[str] = None

class FeedbackResponse(BaseModel):
    id: str
    shop_id: str
    shop_name: Optional[str] = None
    reviewer_id: str
    reviewer_name: Optional[str] = None
    feedback_type: FeedbackType
    status: FeedbackStatus
    rating: Optional[int] = None
    title: str
    description: Optional[str] = None
    images: list[str] = Field(default_factory=list)
    admin_notes: Optional[str] = None
    resolution_notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime] = None