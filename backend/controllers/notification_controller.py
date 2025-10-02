from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase

from models.user import User, UserRole
from models.notification import NotificationResponse, NotificationUpdate, NotificationStatus, NotificationType
from controllers.auth_controller import get_current_user, require_roles
from repositories.notification_repository import NotificationRepository

router = APIRouter(prefix="/notifications", tags=["Notifications"])

@router.get("/", response_model=List[NotificationResponse])
async def get_notifications(
    unread_only: bool = Query(False),
    notification_type: Optional[NotificationType] = Query(None),
    limit: int = Query(50, ge=1, le=500),
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Get notifications for current user"""
    notification_repo = NotificationRepository(db)
    
    # Build filters
    filters = {"user_id": current_user.id}
    
    if unread_only:
        filters["status"] = NotificationStatus.UNREAD.value
    
    if notification_type:
        filters["type"] = notification_type.value
    
    # Get notifications
    notifications = await notification_repo.find_many(
        filters, 
        limit=limit, 
        sort=[("created_at", -1)]
    )
    
    return [NotificationResponse(**notif) for notif in notifications]

@router.get("/unread/count")
async def get_unread_notifications_count(
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Get count of unread notifications"""
    notification_repo = NotificationRepository(db)
    
    count = await notification_repo.count_unread(current_user.id)
    return {"unread_count": count}

@router.put("/{notification_id}/read")
async def mark_notification_as_read(
    notification_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Mark a notification as read"""
    notification_repo = NotificationRepository(db)
    
    success = await notification_repo.mark_as_read(notification_id, current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found or not authorized"
        )
    
    return {"message": "Notification marked as read"}

@router.put("/read-all")
async def mark_all_notifications_as_read(
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Mark all notifications as read for current user"""
    notification_repo = NotificationRepository(db)
    
    count = await notification_repo.mark_all_as_read(current_user.id)
    return {"message": f"Marked {count} notifications as read"}

@router.delete("/{notification_id}")
async def delete_notification(
    notification_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Delete a notification"""
    notification_repo = NotificationRepository(db)
    
    success = await notification_repo.delete_notification(notification_id, current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found or not authorized"
        )
    
    return {"message": "Notification deleted successfully"}

@router.get("/recent", response_model=List[NotificationResponse])
async def get_recent_notifications(
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Get most recent notifications for current user"""
    notification_repo = NotificationRepository(db)
    
    notifications = await notification_repo.find_by_user(
        current_user.id, 
        limit=limit
    )
    
    return [NotificationResponse(**notif.dict()) for notif in notifications]