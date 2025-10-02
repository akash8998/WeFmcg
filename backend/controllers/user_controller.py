from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase

from models.user import User, UserUpdate, UserResponse, UserRole, UserStatus
from security.dependencies import get_current_user, require_roles
from repositories.user_repository import UserRepository

# Global database instance - will be set by server.py
_database = None

def set_database(db: AsyncIOMotorDatabase):
    global _database
    _database = db

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/", response_model=List[UserResponse])
async def get_users(
    role: Optional[UserRole] = Query(None),
    status: Optional[UserStatus] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(require_roles([UserRole.ADMIN]))
):
    """Get all users (Admin only)"""
    user_repo = UserRepository(_database)
    
    if role and status:
        users = await user_repo.find_by_role(role, status, limit)
    elif role:
        users = await user_repo.find_by_role(role, limit=limit)
    else:
        users = await user_repo.get_all_users(skip=skip, limit=limit)
    
    return [UserResponse(**user.dict()) for user in users]

@router.get("/search", response_model=List[UserResponse])
async def search_users(
    q: str = Query(..., min_length=2),
    role: Optional[UserRole] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Search users by name, username, or email"""
    user_repo = UserRepository(_database)
    users = await user_repo.search_users(q, role, limit)
    return [UserResponse(**user.dict()) for user in users]

@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Get user by ID"""
    user_repo = UserRepository(_database)
    
    # Users can view their own profile, admins can view any profile
    if current_user.id != user_id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this user"
        )
    
    user = await user_repo.find_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserResponse(**user.dict())

@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str,
    user_updates: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Update user information"""
    user_repo = UserRepository(_database)
    
    # Users can update their own profile, admins can update any profile
    if current_user.id != user_id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this user"
        )
    
    # Check if user exists
    user = await user_repo.find_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Update user
    update_data = user_updates.dict(exclude_unset=True)
    if update_data:
        success = await user_repo.update_user(user_id, update_data)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to update user"
            )
    
    # Return updated user
    updated_user = await user_repo.find_by_id(user_id)
    return UserResponse(**updated_user.dict())

@router.put("/{user_id}/status")
async def update_user_status(
    user_id: str,
    new_status: UserStatus,
    current_user: User = Depends(require_roles([UserRole.ADMIN])),
    db: AsyncIOMotorDatabase = None
):
    """Update user status (Admin only)"""
    user_repo = UserRepository(_database)
    
    user = await user_repo.find_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    success = await user_repo.update_user(user_id, {"status": new_status.value})
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to update user status"
        )
    
    return {"message": f"User status updated to {new_status.value}"}

@router.get("/role/{role}", response_model=List[UserResponse])
async def get_users_by_role(
    role: UserRole,
    status: Optional[UserStatus] = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Get users by role"""
    user_repo = UserRepository(_database)
    
    # Non-admin users can only see active users
    if current_user.role != UserRole.ADMIN:
        status = UserStatus.ACTIVE
    
    users = await user_repo.find_by_role(role, status, limit)
    return [UserResponse(**user.dict()) for user in users]