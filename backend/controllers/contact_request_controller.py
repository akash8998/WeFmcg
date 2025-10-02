from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase

from models.user import User, UserRole
from models.contact_request import (
    ContactRequestCreate, ContactRequestResponse as ContactResponse, 
    ContactRequestDetail, ContactRequest, RequestStatus
)
from controllers.auth_controller import get_current_user, require_roles
from repositories.contact_request_repository import ContactRequestRepository
from repositories.user_repository import UserRepository
from services.notification_service import NotificationService

router = APIRouter(prefix="/contact-requests", tags=["Contact Requests"])

@router.post("/", response_model=ContactRequestDetail, status_code=status.HTTP_201_CREATED)
async def create_contact_request(
    request_data: ContactRequestCreate,
    current_user: User = Depends(require_roles([UserRole.COMPANY, UserRole.ADMIN])),
    db: AsyncIOMotorDatabase = None
):
    """Create a new contact request (Company to Owner)"""
    request_repo = ContactRequestRepository(db)
    user_repo = UserRepository(db)
    notification_service = NotificationService()
    
    # Verify owner exists and has owner role
    owner = await user_repo.find_by_id(request_data.owner_id)
    if not owner or owner.role != UserRole.OWNER:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Owner not found"
        )
    
    # Check if there's already a pending request
    existing_requests = await request_repo.find_by_company(
        current_user.id, RequestStatus.PENDING, limit=1
    )
    
    for existing in existing_requests:
        if existing.owner_id == request_data.owner_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You already have a pending request to this owner"
            )
    
    # Create contact request
    from datetime import datetime, timedelta
    contact_request = ContactRequest(
        **request_data.dict(),
        company_id=current_user.id,
        expires_at=datetime.utcnow() + timedelta(days=7)  # Expires in 7 days
    )
    
    created_request = await request_repo.create_request(contact_request)
    
    # Create notification for owner
    await notification_service.create_contact_request_notification(
        owner.id,
        current_user.company_name or current_user.full_name,
        created_request.id
    )
    
    # Prepare response with enriched data
    response = ContactRequestDetail(**created_request.dict())
    response.company_name = current_user.company_name or current_user.full_name
    response.company_email = current_user.email
    response.owner_name = owner.full_name
    
    return response

@router.get("/", response_model=List[ContactRequestDetail])
async def get_contact_requests(
    status: Optional[RequestStatus] = Query(None),
    limit: int = Query(50, ge=1, le=500),
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Get contact requests based on user role"""
    request_repo = ContactRequestRepository(db)
    user_repo = UserRepository(db)
    
    # Role-based filtering
    if current_user.role == UserRole.COMPANY:
        requests = await request_repo.find_by_company(current_user.id, status, limit)
    elif current_user.role == UserRole.OWNER:
        requests = await request_repo.find_by_owner(current_user.id, status, limit)
    elif current_user.role == UserRole.ADMIN:
        if status:
            requests = await request_repo.find_many({"status": status.value}, limit=limit, sort=[("created_at", -1)])
        else:
            requests = await request_repo.get_recent_requests(limit)
        requests = [ContactRequest(**req) for req in requests]
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view contact requests"
        )
    
    # Enrich requests with user details
    request_details = []
    for request in requests:
        company = await user_repo.find_by_id(request.company_id)
        owner = await user_repo.find_by_id(request.owner_id)
        
        detail = ContactRequestDetail(**request.dict())
        detail.company_name = company.company_name or company.full_name if company else None
        detail.company_email = company.email if company else None
        detail.owner_name = owner.full_name if owner else None
        request_details.append(detail)
    
    return request_details

@router.get("/{request_id}", response_model=ContactRequestDetail)
async def get_contact_request(
    request_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Get detailed contact request information"""
    request_repo = ContactRequestRepository(db)
    user_repo = UserRepository(db)
    
    contact_request = await request_repo.find_by_id(request_id)
    if not contact_request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contact request not found"
        )
    
    # Check permissions
    if (contact_request.company_id != current_user.id and 
        contact_request.owner_id != current_user.id and 
        current_user.role != UserRole.ADMIN):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this request"
        )
    
    # Enrich with user details
    company = await user_repo.find_by_id(contact_request.company_id)
    owner = await user_repo.find_by_id(contact_request.owner_id)
    
    detail = ContactRequestDetail(**contact_request.dict())
    detail.company_name = company.company_name or company.full_name if company else None
    detail.company_email = company.email if company else None
    detail.owner_name = owner.full_name if owner else None
    
    return detail

@router.post("/{request_id}/respond", response_model=ContactRequestDetail)
async def respond_to_contact_request(
    request_id: str,
    response_data: ContactResponse,
    current_user: User = Depends(require_roles([UserRole.OWNER, UserRole.ADMIN])),
    db: AsyncIOMotorDatabase = None
):
    """Respond to a contact request (Owner only)"""
    request_repo = ContactRequestRepository(db)
    user_repo = UserRepository(db)
    notification_service = NotificationService()
    
    contact_request = await request_repo.find_by_id(request_id)
    if not contact_request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contact request not found"
        )
    
    # Check permissions - only the target owner can respond
    if current_user.role == UserRole.OWNER and contact_request.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to respond to this request"
        )
    
    # Check if already responded
    if contact_request.status != RequestStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Request has already been responded to"
        )
    
    # Prepare update data
    update_data = {
        "status": response_data.status.value,
        "owner_response": response_data.owner_response
    }
    
    # If approved, share contact details
    if response_data.status == RequestStatus.APPROVED:
        update_data["contact_details_shared"] = {
            "email": current_user.email,
            "phone": current_user.phone,
            "full_name": current_user.full_name
        }
    
    # Update request
    success = await request_repo.update_request(request_id, update_data)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to update request"
        )
    
    # Create notification for company
    company = await user_repo.find_by_id(contact_request.company_id)
    if company:
        await notification_service.create_contact_response_notification(
            company.id,
            current_user.full_name,
            request_id,
            response_data.status == RequestStatus.APPROVED
        )
    
    # Return updated request
    updated_request = await request_repo.find_by_id(request_id)
    owner = await user_repo.find_by_id(updated_request.owner_id)
    
    detail = ContactRequestDetail(**updated_request.dict())
    detail.company_name = company.company_name or company.full_name if company else None
    detail.company_email = company.email if company else None
    detail.owner_name = owner.full_name if owner else None
    
    return detail

@router.get("/pending/count")
async def get_pending_requests_count(
    current_user: User = Depends(require_roles([UserRole.OWNER, UserRole.ADMIN])),
    db: AsyncIOMotorDatabase = None
):
    """Get count of pending requests for current owner"""
    request_repo = ContactRequestRepository(db)
    
    if current_user.role == UserRole.OWNER:
        count = await request_repo.count_pending_for_owner(current_user.id)
    else:  # Admin
        count = await request_repo.count({"status": RequestStatus.PENDING.value})
    
    return {"pending_count": count}