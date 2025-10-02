from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase

from models.user import User, UserRole
from models.shop import ShopCreate, ShopUpdate, ShopResponse, Shop, ShopCategory, ShopStatus
from controllers.auth_controller import get_current_user, require_roles
from repositories.shop_repository import ShopRepository
from repositories.user_repository import UserRepository

router = APIRouter(prefix="/shops", tags=["Shops"])

@router.post("/", response_model=ShopResponse, status_code=status.HTTP_201_CREATED)
async def create_shop(
    shop_data: ShopCreate,
    current_user: User = Depends(require_roles([UserRole.SHOP, UserRole.ADMIN])),
    db: AsyncIOMotorDatabase = None
):
    """Create a new shop"""
    shop_repo = ShopRepository(db)
    user_repo = UserRepository(db)
    
    # For shop role, they can only create shops for themselves
    owner_id = current_user.id if current_user.role == UserRole.SHOP else current_user.id
    
    # Create shop
    shop = Shop(
        **shop_data.dict(),
        owner_id=owner_id
    )
    
    created_shop = await shop_repo.create_shop(shop)
    
    # Get owner details for response
    owner = await user_repo.find_by_id(created_shop.owner_id)
    shop_response = ShopResponse(**created_shop.dict())
    shop_response.owner_name = owner.full_name if owner else None
    
    return shop_response

@router.get("/", response_model=List[ShopResponse])
async def get_shops(
    category: Optional[ShopCategory] = Query(None),
    city: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Get all shops with optional filtering"""
    shop_repo = ShopRepository(db)
    user_repo = UserRepository(db)
    
    # Role-based filtering
    if current_user.role == UserRole.SHOP:
        # Shop users can only see their own shops
        shops = await shop_repo.find_by_owner(current_user.id)
    elif category and city:
        shops = await shop_repo.find_by_category(category, city, limit)
    elif category:
        shops = await shop_repo.find_by_category(category, limit=limit)
    elif city:
        shops = await shop_repo.find_by_location(city, limit=limit)
    else:
        shops = await shop_repo.get_all_shops(skip=skip, limit=limit)
    
    # Enrich with owner details
    shop_responses = []
    for shop in shops:
        owner = await user_repo.find_by_id(shop.owner_id)
        shop_response = ShopResponse(**shop.dict())
        shop_response.owner_name = owner.full_name if owner else None
        shop_responses.append(shop_response)
    
    return shop_responses

@router.get("/search", response_model=List[ShopResponse])
async def search_shops(
    q: str = Query(..., min_length=2),
    city: Optional[str] = Query(None),
    category: Optional[ShopCategory] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Search shops by name, description, or address"""
    shop_repo = ShopRepository(db)
    user_repo = UserRepository(db)
    
    shops = await shop_repo.search_shops(q, city, category, limit)
    
    # Enrich with owner details
    shop_responses = []
    for shop in shops:
        owner = await user_repo.find_by_id(shop.owner_id)
        shop_response = ShopResponse(**shop.dict())
        shop_response.owner_name = owner.full_name if owner else None
        shop_responses.append(shop_response)
    
    return shop_responses

@router.get("/{shop_id}", response_model=ShopResponse)
async def get_shop(
    shop_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Get shop by ID"""
    shop_repo = ShopRepository(db)
    user_repo = UserRepository(db)
    
    shop = await shop_repo.find_by_id(shop_id)
    if not shop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shop not found"
        )
    
    # Check permissions - shop owners can only view their own shops (except admins)
    if current_user.role == UserRole.SHOP and shop.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this shop"
        )
    
    # Enrich with owner details
    owner = await user_repo.find_by_id(shop.owner_id)
    shop_response = ShopResponse(**shop.dict())
    shop_response.owner_name = owner.full_name if owner else None
    
    return shop_response

@router.put("/{shop_id}", response_model=ShopResponse)
async def update_shop(
    shop_id: str,
    shop_updates: ShopUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Update shop information"""
    shop_repo = ShopRepository(db)
    user_repo = UserRepository(db)
    
    shop = await shop_repo.find_by_id(shop_id)
    if not shop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shop not found"
        )
    
    # Check permissions
    owner_id = None
    if current_user.role == UserRole.SHOP:
        if shop.owner_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update this shop"
            )
        owner_id = current_user.id
    
    # Update shop
    update_data = shop_updates.dict(exclude_unset=True)
    if update_data:
        success = await shop_repo.update_shop(shop_id, update_data, owner_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to update shop"
            )
    
    # Return updated shop
    updated_shop = await shop_repo.find_by_id(shop_id)
    owner = await user_repo.find_by_id(updated_shop.owner_id)
    shop_response = ShopResponse(**updated_shop.dict())
    shop_response.owner_name = owner.full_name if owner else None
    
    return shop_response

@router.delete("/{shop_id}")
async def delete_shop(
    shop_id: str,
    current_user: User = Depends(require_roles([UserRole.ADMIN, UserRole.SHOP])),
    db: AsyncIOMotorDatabase = None
):
    """Delete shop (soft delete by setting status to inactive)"""
    shop_repo = ShopRepository(db)
    
    shop = await shop_repo.find_by_id(shop_id)
    if not shop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shop not found"
        )
    
    # Check permissions
    if current_user.role == UserRole.SHOP and shop.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this shop"
        )
    
    # Soft delete by updating status
    success = await shop_repo.update_shop(shop_id, {"status": ShopStatus.INACTIVE.value})
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to delete shop"
        )
    
    return {"message": "Shop deleted successfully"}

@router.get("/owner/{owner_id}", response_model=List[ShopResponse])
async def get_shops_by_owner(
    owner_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Get all shops owned by a specific owner"""
    shop_repo = ShopRepository(db)
    user_repo = UserRepository(db)
    
    # Check permissions - users can only view their own shops (except admins)
    if current_user.role != UserRole.ADMIN and current_user.id != owner_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view these shops"
        )
    
    shops = await shop_repo.find_by_owner(owner_id)
    
    # Enrich with owner details
    owner = await user_repo.find_by_id(owner_id)
    shop_responses = []
    for shop in shops:
        shop_response = ShopResponse(**shop.dict())
        shop_response.owner_name = owner.full_name if owner else None
        shop_responses.append(shop_response)
    
    return shop_responses