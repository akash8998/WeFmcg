from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from enum import Enum
import uuid

class NotificationType(str, Enum):
    CONTACT_REQUEST = "contact_request"
    CONTACT_APPROVED = "contact_approved"
    CONTACT_REJECTED = "contact_rejected"
    FEEDBACK_RECEIVED = "feedback_received"
    SUPPLY_STOP_ALERT = "supply_stop_alert"
    ACCOUNT_STATUS = "account_status"
    SYSTEM_ALERT = "system_alert"

class NotificationPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class NotificationStatus(str, Enum):
    UNREAD = "unread"
    READ = "read"
    ARCHIVED = "archived"

class Notification(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    type: NotificationType
    priority: NotificationPriority = NotificationPriority.MEDIUM
    status: NotificationStatus = NotificationStatus.UNREAD
    title: str
    message: str
    
    # Additional data specific to notification type
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    # Action URLs or identifiers
    action_url: Optional[str] = None
    related_entity_id: Optional[str] = None
    related_entity_type: Optional[str] = None
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    read_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None

class NotificationCreate(BaseModel):
    user_id: str
    type: NotificationType
    priority: NotificationPriority = NotificationPriority.MEDIUM
    title: str
    message: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    action_url: Optional[str] = None
    related_entity_id: Optional[str] = None
    related_entity_type: Optional[str] = None
    expires_at: Optional[datetime] = None

class NotificationUpdate(BaseModel):
    status: Optional[NotificationStatus] = None
    read_at: Optional[datetime] = None

class NotificationResponse(BaseModel):
    id: str
    type: NotificationType
    priority: NotificationPriority
    status: NotificationStatus
    title: str
    message: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    action_url: Optional[str] = None
    related_entity_id: Optional[str] = None
    related_entity_type: Optional[str] = None
    created_at: datetime
    read_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None