from fastapi import APIRouter, Depends, HTTPException, status
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorDatabase

from models.user import UserCreate, UserLogin, UserResponse, User, UserRole
from models.auth import LoginResponse, ChangePassword
from security.jwt_handler import JWTHandler
from security.dependencies import get_current_user, require_roles, set_database
from repositories.user_repository import UserRepository

router = APIRouter(prefix="/auth", tags=["Authentication"])

# Global database instance
_database = None

def set_database(db: AsyncIOMotorDatabase):
    global _database
    _database = db
    # Also set it in security dependencies
    from security.dependencies import set_database as set_sec_db
    set_sec_db(db)

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: AsyncIOMotorDatabase = None):
    """Register a new user"""
    user_repo = UserRepository(_database)
    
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
    hashed_password = JWTHandler.get_password_hash(user_data.password)
    user = User(
        **user_data.dict(exclude={"password"}),
        password_hash=hashed_password
    )
    
    created_user = await user_repo.create_user(user)
    return UserResponse(**created_user.dict())

@router.post("/login", response_model=LoginResponse)
async def login(user_credentials: UserLogin, db: AsyncIOMotorDatabase = None):
    """Login user and return JWT token"""
    user_repo = UserRepository(_database)
    
    # Find user by username
    user = await user_repo.find_by_username(user_credentials.username)
    if not user or not JWTHandler.verify_password(user_credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Update last login
    await user_repo.update_last_login(user.id)
    
    # Generate login response with token
    login_response = JWTHandler.generate_login_response(user)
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
    user_repo = UserRepository(_database)
    
    # Verify current password
    if not JWTHandler.verify_password(password_data.current_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    
    # Update password
    new_hashed_password = JWTHandler.get_password_hash(password_data.new_password)
    await user_repo.update_user(current_user.id, {"password_hash": new_hashed_password})
    
    return {"message": "Password changed successfully"}

@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    """Logout user (in a real implementation, you might want to blacklist the token)"""
    return {"message": "Logged out successfully"}