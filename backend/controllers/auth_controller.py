from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import List
from datetime import datetime

from models.user import UserCreate, UserLogin, UserResponse, User, UserRole
from models.auth import LoginResponse, ChangePassword
from services.auth_service import AuthService
from repositories.user_repository import UserRepository
from motor.motor_asyncio import AsyncIOMotorDatabase

router = APIRouter(prefix="/auth", tags=["Authentication"])
security = HTTPBearer()

# This will be set from server.py
_database = None

def set_database(db):
    global _database
    _database = db

# Dependency to get current user
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> User:
    """Get current authenticated user"""
    token = credentials.credentials
    token_data = AuthService.verify_token(token)
    
    user_repo = UserRepository(_database)
    user = await user_repo.find_by_id(token_data.user_id)
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user

# Dependency to check role permissions
def require_roles(allowed_roles: List[UserRole]):
    def role_checker(current_user: User = Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return current_user
    return role_checker

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: AsyncIOMotorDatabase = None):
    """Register a new user"""
    user_repo = UserRepository(db)
    
    # Check if username or email already exists
    existing_user = await user_repo.find_by_username(user_data.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    existing_email = await user_repo.find_by_email(user_data.email)
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    hashed_password = AuthService.get_password_hash(user_data.password)
    user = User(
        **user_data.dict(exclude={"password"}),
        password_hash=hashed_password
    )
    
    created_user = await user_repo.create_user(user)
    return UserResponse(**created_user.dict())

@router.post("/login", response_model=LoginResponse)
async def login(user_credentials: UserLogin, db: AsyncIOMotorDatabase = None):
    """Login user and return JWT token"""
    user_repo = UserRepository(db)
    
    # Find user by username
    user = await user_repo.find_by_username(user_credentials.username)
    if not user or not AuthService.verify_password(user_credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Update last login
    await user_repo.update_last_login(user.id)
    
    # Generate login response with token
    login_response = AuthService.generate_login_response(user)
    return LoginResponse(**login_response)

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return UserResponse(**current_user.dict())

@router.post("/change-password")
async def change_password(
    password_data: ChangePassword, 
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Change user password"""
    user_repo = UserRepository(db)
    
    # Verify current password
    if not AuthService.verify_password(password_data.current_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    
    # Update password
    new_hashed_password = AuthService.get_password_hash(password_data.new_password)
    await user_repo.update_user(current_user.id, {"password_hash": new_hashed_password})
    
    return {"message": "Password changed successfully"}

@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    """Logout user (in a real implementation, you might want to blacklist the token)"""
    return {"message": "Logged out successfully"}