from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from models.notification import Notification, NotificationCreate, NotificationType, NotificationPriority
from models.user import UserRole
from repositories.notification_repository import NotificationRepository

class NotificationService:
    def __init__(self):
        self.notification_repo = NotificationRepository()
    
    async def create_notification(self, notification_data: NotificationCreate) -> Notification:
        """Create a new notification"""
        notification = Notification(**notification_data.dict())
        return await self.notification_repo.create(notification)
    
    async def create_contact_request_notification(self, owner_id: str, company_name: str, request_id: str) -> Notification:
        """Create notification for contact request"""
        notification_data = NotificationCreate(
            user_id=owner_id,
            type=NotificationType.CONTACT_REQUEST,
            priority=NotificationPriority.MEDIUM,
            title="New Contact Request",
            message=f"{company_name} has requested to contact you. Please review and respond.",
            related_entity_id=request_id,
            related_entity_type="contact_request",
            action_url=f"/dashboard/contact-requests/{request_id}"
        )
        return await self.create_notification(notification_data)
    
    async def create_contact_response_notification(self, company_id: str, owner_name: str, request_id: str, approved: bool) -> Notification:
        """Create notification for contact request response"""
        status = "approved" if approved else "rejected"
        notification_type = NotificationType.CONTACT_APPROVED if approved else NotificationType.CONTACT_REJECTED
        
        notification_data = NotificationCreate(
            user_id=company_id,
            type=notification_type,
            priority=NotificationPriority.MEDIUM,
            title=f"Contact Request {status.title()}",
            message=f"{owner_name} has {status} your contact request.",
            related_entity_id=request_id,
            related_entity_type="contact_request",
            action_url=f"/dashboard/contact-requests/{request_id}"
        )
        return await self.create_notification(notification_data)
    
    async def create_feedback_notification(self, shop_owner_id: str, reviewer_name: str, feedback_type: str, shop_name: str, feedback_id: str) -> Notification:
        """Create notification for new feedback"""
        notification_data = NotificationCreate(
            user_id=shop_owner_id,
            type=NotificationType.FEEDBACK_RECEIVED,
            priority=NotificationPriority.HIGH if feedback_type == "negative" else NotificationPriority.MEDIUM,
            title=f"New {feedback_type.title()} Feedback",
            message=f"{reviewer_name} has left {feedback_type} feedback for {shop_name}.",
            related_entity_id=feedback_id,
            related_entity_type="feedback",
            action_url=f"/dashboard/feedback/{feedback_id}"
        )
        return await self.create_notification(notification_data)
    
    async def create_supply_stop_alert(self, user_ids: List[str], shop_name: str, shop_id: str) -> List[Notification]:
        """Create supply stop alert notifications for multiple users"""
        notifications = []
        for user_id in user_ids:
            notification_data = NotificationCreate(
                user_id=user_id,
                type=NotificationType.SUPPLY_STOP_ALERT,
                priority=NotificationPriority.CRITICAL,
                title="Supply Stop Alert",
                message=f"ALERT: {shop_name} has received 5 or more negative feedback entries. Consider stopping supply immediately.",
                related_entity_id=shop_id,
                related_entity_type="shop",
                action_url=f"/dashboard/shops/{shop_id}",
                expires_at=datetime.utcnow() + timedelta(days=30)
            )
            notification = await self.create_notification(notification_data)
            notifications.append(notification)
        return notifications
    
    async def get_user_notifications(self, user_id: str, limit: int = 50, unread_only: bool = False) -> List[Notification]:
        """Get notifications for a user"""
        filters = {"user_id": user_id}
        if unread_only:
            filters["status"] = "unread"
        
        return await self.notification_repo.find_many(filters, limit=limit, sort=[("created_at", -1)])
    
    async def mark_as_read(self, notification_id: str, user_id: str) -> bool:
        """Mark notification as read"""
        return await self.notification_repo.update(
            notification_id,
            {"status": "read", "read_at": datetime.utcnow()},
            user_id=user_id
        )
    
    async def get_unread_count(self, user_id: str) -> int:
        """Get count of unread notifications"""
        return await self.notification_repo.count({"user_id": user_id, "status": "unread"})