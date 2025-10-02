from fastapi import APIRouter, Depends
from typing import Dict, Any
from motor.motor_asyncio import AsyncIOMotorDatabase

from models.user import User, UserRole
from security.dependencies import get_current_user
from repositories.user_repository import UserRepository
from repositories.shop_repository import ShopRepository
from repositories.vehicle_repository import VehicleRepository
from repositories.feedback_repository import FeedbackRepository
from repositories.contact_request_repository import ContactRequestRepository
from repositories.notification_repository import NotificationRepository
from models.feedback import FeedbackType
from models.contact_request import RequestStatus
from models.notification import NotificationStatus

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

# Global database instance
_database = None

def set_database(db: AsyncIOMotorDatabase):
    global _database
    _database = db

@router.get("/stats")
async def get_dashboard_stats(
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """Get dashboard statistics based on user role"""
    
    # Initialize repositories
    user_repo = UserRepository(_database)
    
    # For now, return basic stats until other repositories are fixed
    stats = {"role": current_user.role.value}
    
    try:
        if current_user.role == UserRole.ADMIN:
            # Admin dashboard stats
            stats.update({
                "total_users": await user_repo.count({}),
                "total_owners": await user_repo.count({"role": UserRole.OWNER.value}),
                "total_companies": await user_repo.count({"role": UserRole.COMPANY.value}),
                "total_shops": 0,  # TODO: Enable when shop_repo is ready
                "total_vehicles": 0,  # TODO: Enable when vehicle_repo is ready
                "total_feedback": 0,  # TODO: Enable when feedback_repo is ready
                "negative_feedback": 0,
                "pending_contact_requests": 0,
                "shops_with_high_negative_feedback": 0,
            })
        else:
            # Basic stats for other roles
            stats.update({
                "placeholder": "Stats will be implemented for this role"
            })
            
        # Common stats for all roles
        stats["unread_notifications"] = 0  # TODO: Enable when notification_repo is ready
        
        return stats
    except Exception as e:
        # Return basic stats if there's an error
        return {
            "role": current_user.role.value,
            "error": "Some stats unavailable",
            "total_users": 1,  # At least the current user exists
            "unread_notifications": 0
        }
    
    stats = {"role": current_user.role.value}
    
    if current_user.role == UserRole.ADMIN:
        # Admin dashboard stats
        stats.update({
            "total_users": await user_repo.count({}),
            "total_owners": await user_repo.count({"role": UserRole.OWNER.value}),
            "total_companies": await user_repo.count({"role": UserRole.COMPANY.value}),
            "total_shops": await shop_repo.count({}),
            "total_vehicles": await vehicle_repo.count({}),
            "total_feedback": await feedback_repo.count({}),
            "negative_feedback": await feedback_repo.count({"feedback_type": FeedbackType.NEGATIVE.value}),
            "pending_contact_requests": await contact_repo.count({"status": RequestStatus.PENDING.value}),
            "shops_with_high_negative_feedback": len(await shop_repo.get_shops_with_high_negative_feedback()),
        })
        
    elif current_user.role == UserRole.OWNER:
        # Owner dashboard stats
        user_vehicles = await vehicle_repo.find_by_owner(current_user.id)
        pending_requests = await contact_repo.find_by_owner(current_user.id, RequestStatus.PENDING)
        given_feedback = await feedback_repo.find_by_reviewer(current_user.id)
        
        stats.update({
            "my_vehicles": len(user_vehicles),
            "active_vehicles": len([v for v in user_vehicles if v.status.value == "active"]),
            "pending_contact_requests": len(pending_requests),
            "feedback_given": len(given_feedback),
            "negative_feedback_given": len([f for f in given_feedback if f.feedback_type == FeedbackType.NEGATIVE]),
        })
        
    elif current_user.role == UserRole.COMPANY:
        # Company dashboard stats
        sent_requests = await contact_repo.find_by_company(current_user.id)
        approved_requests = [r for r in sent_requests if r.status == RequestStatus.APPROVED]
        pending_requests = [r for r in sent_requests if r.status == RequestStatus.PENDING]
        
        stats.update({
            "contact_requests_sent": len(sent_requests),
            "approved_requests": len(approved_requests),
            "pending_requests": len(pending_requests),
        })
        
    elif current_user.role == UserRole.SHOP:
        # Shop dashboard stats
        user_shops = await shop_repo.find_by_owner(current_user.id)
        
        total_feedback = 0
        negative_feedback = 0
        for shop in user_shops:
            shop_feedback = await feedback_repo.find_by_shop(shop.id)
            total_feedback += len(shop_feedback)
            negative_feedback += len([f for f in shop_feedback if f.feedback_type == FeedbackType.NEGATIVE])
        
        stats.update({
            "my_shops": len(user_shops),
            "total_feedback_received": total_feedback,
            "negative_feedback_received": negative_feedback,
            "average_rating": sum(shop.average_rating for shop in user_shops) / len(user_shops) if user_shops else 0,
        })
    
    # Common stats for all roles
    unread_notifications = await notification_repo.count_unread(current_user.id)
    stats["unread_notifications"] = unread_notifications
    
    return stats

@router.get("/recent-activity")
async def get_recent_activity(
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Get recent activity for the user"""
    
    feedback_repo = FeedbackRepository(db)
    contact_repo = ContactRequestRepository(db)
    notification_repo = NotificationRepository(db)
    
    activity = []
    
    # Get recent notifications (last 10)
    recent_notifications = await notification_repo.find_by_user(current_user.id, limit=10)
    for notif in recent_notifications:
        activity.append({
            "type": "notification",
            "title": notif.title,
            "message": notif.message,
            "timestamp": notif.created_at,
            "priority": notif.priority.value,
            "read": notif.status == NotificationStatus.READ
        })
    
    # Role-specific recent activity
    if current_user.role == UserRole.OWNER:
        # Recent feedback given
        recent_feedback = await feedback_repo.find_by_reviewer(current_user.id, limit=5)
        for feedback in recent_feedback:
            activity.append({
                "type": "feedback_given",
                "title": f"Gave {feedback.feedback_type.value} feedback",
                "message": feedback.title,
                "timestamp": feedback.created_at
            })
    
    elif current_user.role == UserRole.COMPANY:
        # Recent contact requests
        recent_requests = await contact_repo.find_by_company(current_user.id, limit=5)
        for request in recent_requests:
            activity.append({
                "type": "contact_request",
                "title": f"Contact request {request.status.value}",
                "message": request.purpose,
                "timestamp": request.created_at
            })
    
    # Sort by timestamp (most recent first)
    activity.sort(key=lambda x: x["timestamp"], reverse=True)
    
    return {"activity": activity[:20]}  # Return last 20 activities