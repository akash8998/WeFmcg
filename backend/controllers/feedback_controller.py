from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase

from models.user import User, UserRole
from models.feedback import FeedbackCreate, FeedbackUpdate, FeedbackResponse, Feedback, FeedbackType, FeedbackStatus
from controllers.auth_controller import get_current_user, require_roles
from repositories.feedback_repository import FeedbackRepository
from repositories.shop_repository import ShopRepository
from repositories.user_repository import UserRepository
from services.notification_service import NotificationService

router = APIRouter(prefix="/feedback", tags=["Feedback"])

@router.post("/", response_model=FeedbackResponse, status_code=status.HTTP_201_CREATED)
async def create_feedback(
    feedback_data: FeedbackCreate,
    current_user: User = Depends(require_roles([UserRole.OWNER, UserRole.ADMIN])),
    db: AsyncIOMotorDatabase = None
):
    """Create new feedback for a shop (Owner only)"""
    feedback_repo = FeedbackRepository(db)
    shop_repo = ShopRepository(db)
    user_repo = UserRepository(db)
    notification_service = NotificationService()
    
    # Verify shop exists
    shop = await shop_repo.find_by_id(feedback_data.shop_id)
    if not shop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shop not found"
        )
    
    # Create feedback
    feedback = Feedback(
        **feedback_data.dict(),
        reviewer_id=current_user.id
    )
    
    created_feedback = await feedback_repo.create_feedback(feedback)
    
    # Update shop feedback statistics
    stats = await feedback_repo.get_shop_feedback_stats(feedback_data.shop_id)
    await shop_repo.update_feedback_stats(
        feedback_data.shop_id,
        stats["negative_count"],
        stats["total_count"],
        stats["average_rating"]
    )
    
    # Create notification for shop owner
    shop_owner = await user_repo.find_by_id(shop.owner_id)
    if shop_owner:
        await notification_service.create_feedback_notification(
            shop.owner_id,
            current_user.full_name,
            feedback_data.feedback_type.value,
            shop.name,
            created_feedback.id
        )
    
    # Check if supply stop alert is needed (≥5 negative feedback)
    if (feedback_data.feedback_type == FeedbackType.NEGATIVE and 
        stats["negative_count"] >= 5):
        
        # Get all suppliers for this shop and send alerts
        if shop.supplier_ids:
            await notification_service.create_supply_stop_alert(
                shop.supplier_ids,
                shop.name,
                shop.id
            )
    
    # Prepare response
    feedback_response = FeedbackResponse(**created_feedback.dict())
    feedback_response.shop_name = shop.name
    feedback_response.reviewer_name = current_user.full_name
    
    return feedback_response

@router.get("/", response_model=List[FeedbackResponse])
async def get_feedback(
    shop_id: Optional[str] = Query(None),
    reviewer_id: Optional[str] = Query(None),
    feedback_type: Optional[FeedbackType] = Query(None),
    status: Optional[FeedbackStatus] = Query(None),
    limit: int = Query(50, ge=1, le=500),
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Get feedback with filtering options"""
    feedback_repo = FeedbackRepository(db)
    shop_repo = ShopRepository(db)
    user_repo = UserRepository(db)
    
    # Role-based access control
    if current_user.role == UserRole.OWNER:
        # Owners can only see feedback they've given
        reviewer_id = current_user.id
    elif current_user.role == UserRole.SHOP and shop_id:
        # Shop owners can see feedback for their shops only
        shop = await shop_repo.find_by_id(shop_id)
        if not shop or shop.owner_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to view this feedback"
            )
    
    # Get feedback based on filters
    if shop_id:
        feedback_list = await feedback_repo.find_by_shop(shop_id, feedback_type, limit)
    elif reviewer_id:
        feedback_list = await feedback_repo.find_by_reviewer(reviewer_id, limit)
    elif status:
        feedback_list = await feedback_repo.get_feedback_by_status(status, limit)
    else:
        # Admin can see all recent feedback
        if current_user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to view all feedback"
            )
        feedback_list = await feedback_repo.get_recent_feedback(limit)
    
    # Enrich feedback with shop and reviewer details
    feedback_responses = []
    for feedback in feedback_list:
        shop = await shop_repo.find_by_id(feedback.shop_id)
        reviewer = await user_repo.find_by_id(feedback.reviewer_id)
        
        feedback_response = FeedbackResponse(**feedback.dict())
        feedback_response.shop_name = shop.name if shop else None
        feedback_response.reviewer_name = reviewer.full_name if reviewer else None
        feedback_responses.append(feedback_response)
    
    return feedback_responses

@router.get("/{feedback_id}", response_model=FeedbackResponse)
async def get_feedback_detail(
    feedback_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Get detailed feedback information"""
    feedback_repo = FeedbackRepository(db)
    shop_repo = ShopRepository(db)
    user_repo = UserRepository(db)
    
    feedback = await feedback_repo.find_by_id(feedback_id)
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Feedback not found"
        )
    
    # Check permissions
    shop = await shop_repo.find_by_id(feedback.shop_id)
    if (current_user.role == UserRole.OWNER and feedback.reviewer_id != current_user.id) or \
       (current_user.role == UserRole.SHOP and shop and shop.owner_id != current_user.id):
        if current_user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to view this feedback"
            )
    
    # Enrich with details
    reviewer = await user_repo.find_by_id(feedback.reviewer_id)
    
    feedback_response = FeedbackResponse(**feedback.dict())
    feedback_response.shop_name = shop.name if shop else None
    feedback_response.reviewer_name = reviewer.full_name if reviewer else None
    
    return feedback_response

@router.put("/{feedback_id}", response_model=FeedbackResponse)
async def update_feedback(
    feedback_id: str,
    feedback_updates: FeedbackUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Update feedback (reviewer or admin only)"""
    feedback_repo = FeedbackRepository(db)
    shop_repo = ShopRepository(db)
    user_repo = UserRepository(db)
    
    feedback = await feedback_repo.find_by_id(feedback_id)
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Feedback not found"
        )
    
    # Check permissions
    reviewer_id = None
    if current_user.role == UserRole.OWNER:
        if feedback.reviewer_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update this feedback"
            )
        reviewer_id = current_user.id
    elif current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update feedback"
        )
    
    # Update feedback
    update_data = feedback_updates.dict(exclude_unset=True)
    if update_data:
        success = await feedback_repo.update_feedback(feedback_id, update_data, reviewer_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to update feedback"
            )
    
    # If feedback type changed, update shop statistics
    if "feedback_type" in update_data:
        stats = await feedback_repo.get_shop_feedback_stats(feedback.shop_id)
        await shop_repo.update_feedback_stats(
            feedback.shop_id,
            stats["negative_count"],
            stats["total_count"],
            stats["average_rating"]
        )
    
    # Return updated feedback
    updated_feedback = await feedback_repo.find_by_id(feedback_id)
    shop = await shop_repo.find_by_id(updated_feedback.shop_id)
    reviewer = await user_repo.find_by_id(updated_feedback.reviewer_id)
    
    feedback_response = FeedbackResponse(**updated_feedback.dict())
    feedback_response.shop_name = shop.name if shop else None
    feedback_response.reviewer_name = reviewer.full_name if reviewer else None
    
    return feedback_response

@router.get("/shop/{shop_id}/stats")
async def get_shop_feedback_stats(
    shop_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Get feedback statistics for a shop"""
    feedback_repo = FeedbackRepository(db)
    shop_repo = ShopRepository(db)
    
    # Verify shop exists and check permissions
    shop = await shop_repo.find_by_id(shop_id)
    if not shop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shop not found"
        )
    
    if current_user.role == UserRole.SHOP and shop.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view these statistics"
        )
    
    stats = await feedback_repo.get_shop_feedback_stats(shop_id)
    return {
        "shop_id": shop_id,
        "shop_name": shop.name,
        **stats
    }