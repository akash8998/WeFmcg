from typing import Optional, List
from motor.motor_asyncio import AsyncIOMotorDatabase
from .base_repository import BaseRepository
from models.notification import Notification, NotificationStatus, NotificationType

class NotificationRepository(BaseRepository):
    def __init__(self, db: AsyncIOMotorDatabase):
        super().__init__(db.notifications)
        self.db = db
    
    async def create_notification(self, notification: Notification) -> Notification:
        """Create new notification"""
        notification_dict = notification.dict()
        created_notification = await self.create(notification_dict)
        return Notification(**created_notification)
    
    async def find_by_id(self, notification_id: str) -> Optional[Notification]:
        """Find notification by ID"""
        notification_data = await super().find_by_id(notification_id)
        return Notification(**notification_data) if notification_data else None
    
    async def find_by_user(self, user_id: str, status: Optional[NotificationStatus] = None, limit: int = 50) -> List[Notification]:
        """Find notifications for a specific user"""
        filters = {"user_id": user_id}
        if status:
            filters["status"] = status.value
        
        notification_data = await self.find_many(filters, limit=limit, sort=[("created_at", -1)])
        return [Notification(**data) for data in notification_data]
    
    async def count_unread(self, user_id: str) -> int:
        """Count unread notifications for a user"""
        return await self.count({
            "user_id": user_id,
            "status": NotificationStatus.UNREAD.value
        })
    
    async def mark_as_read(self, notification_id: str, user_id: str) -> bool:
        """Mark notification as read"""
        from datetime import datetime
        filters = {"id": notification_id, "user_id": user_id}
        updates = {"status": NotificationStatus.READ.value, "read_at": datetime.utcnow()}
        
        result = await self.collection.update_one(filters, {"$set": updates})
        return result.modified_count > 0
    
    async def mark_all_as_read(self, user_id: str) -> int:
        """Mark all notifications as read for a user"""
        from datetime import datetime
        filters = {"user_id": user_id, "status": NotificationStatus.UNREAD.value}
        updates = {"status": NotificationStatus.READ.value, "read_at": datetime.utcnow()}
        
        result = await self.collection.update_many(filters, {"$set": updates})
        return result.modified_count
    
    async def delete_notification(self, notification_id: str, user_id: str) -> bool:
        """Delete notification"""
        return await self.delete(notification_id, user_id)
    
    async def cleanup_expired_notifications(self) -> int:
        """Delete expired notifications"""
        from datetime import datetime
        result = await self.collection.delete_many({
            "expires_at": {"$lt": datetime.utcnow()}
        })
        return result.deleted_count