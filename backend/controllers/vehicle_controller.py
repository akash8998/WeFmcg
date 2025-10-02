from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase

from models.user import User, UserRole
from models.vehicle import VehicleCreate, VehicleUpdate, VehicleResponse, Vehicle, VehicleType, VehicleStatus
from controllers.auth_controller import get_current_user, require_roles
from repositories.vehicle_repository import VehicleRepository
from repositories.user_repository import UserRepository

router = APIRouter(prefix="/vehicles", tags=["Vehicles"])

@router.post("/", response_model=VehicleResponse, status_code=status.HTTP_201_CREATED)
async def create_vehicle(
    vehicle_data: VehicleCreate,
    current_user: User = Depends(require_roles([UserRole.OWNER, UserRole.ADMIN])),
    db: AsyncIOMotorDatabase = None
):
    """Create a new vehicle (Owner only)"""
    vehicle_repo = VehicleRepository(db)
    user_repo = UserRepository(db)
    
    # Check if vehicle number already exists
    existing_vehicle = await vehicle_repo.find_by_vehicle_number(vehicle_data.vehicle_number)
    if existing_vehicle:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Vehicle number already registered"
        )
    
    # For owner role, they can only create vehicles for themselves
    owner_id = current_user.id if current_user.role == UserRole.OWNER else current_user.id
    
    # Create vehicle
    vehicle = Vehicle(
        **vehicle_data.dict(),
        owner_id=owner_id
    )
    
    created_vehicle = await vehicle_repo.create_vehicle(vehicle)
    
    # Get owner details for response
    owner = await user_repo.find_by_id(created_vehicle.owner_id)
    vehicle_response = VehicleResponse(**created_vehicle.dict())
    vehicle_response.owner_name = owner.full_name if owner else None
    
    return vehicle_response

@router.get("/", response_model=List[VehicleResponse])
async def get_vehicles(
    vehicle_type: Optional[VehicleType] = Query(None),
    status: Optional[VehicleStatus] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Get vehicles with optional filtering"""
    vehicle_repo = VehicleRepository(db)
    user_repo = UserRepository(db)
    
    # Role-based filtering
    if current_user.role == UserRole.OWNER:
        # Owners can only see their own vehicles
        vehicles = await vehicle_repo.find_by_owner(current_user.id, status)
    elif vehicle_type:
        vehicles = await vehicle_repo.find_by_type(vehicle_type, limit=limit)
    else:
        vehicles = await vehicle_repo.get_all_vehicles(skip=skip, limit=limit)
    
    # Enrich with owner details
    vehicle_responses = []
    for vehicle in vehicles:
        owner = await user_repo.find_by_id(vehicle.owner_id)
        vehicle_response = VehicleResponse(**vehicle.dict())
        vehicle_response.owner_name = owner.full_name if owner else None
        vehicle_responses.append(vehicle_response)
    
    return vehicle_responses

@router.get("/search", response_model=List[VehicleResponse])
async def search_vehicles(
    q: str = Query(..., min_length=2),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Search vehicles by number, make, model, or driver name"""
    vehicle_repo = VehicleRepository(db)
    user_repo = UserRepository(db)
    
    # Role-based search
    owner_id = current_user.id if current_user.role == UserRole.OWNER else None
    vehicles = await vehicle_repo.search_vehicles(q, owner_id, limit)
    
    # Enrich with owner details
    vehicle_responses = []
    for vehicle in vehicles:
        owner = await user_repo.find_by_id(vehicle.owner_id)
        vehicle_response = VehicleResponse(**vehicle.dict())
        vehicle_response.owner_name = owner.full_name if owner else None
        vehicle_responses.append(vehicle_response)
    
    return vehicle_responses

@router.get("/{vehicle_id}", response_model=VehicleResponse)
async def get_vehicle(
    vehicle_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Get vehicle by ID"""
    vehicle_repo = VehicleRepository(db)
    user_repo = UserRepository(db)
    
    vehicle = await vehicle_repo.find_by_id(vehicle_id)
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found"
        )
    
    # Check permissions - owners can only view their own vehicles (except admins)
    if current_user.role == UserRole.OWNER and vehicle.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this vehicle"
        )
    
    # Enrich with owner details
    owner = await user_repo.find_by_id(vehicle.owner_id)
    vehicle_response = VehicleResponse(**vehicle.dict())
    vehicle_response.owner_name = owner.full_name if owner else None
    
    return vehicle_response

@router.put("/{vehicle_id}", response_model=VehicleResponse)
async def update_vehicle(
    vehicle_id: str,
    vehicle_updates: VehicleUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Update vehicle information"""
    vehicle_repo = VehicleRepository(db)
    user_repo = UserRepository(db)
    
    vehicle = await vehicle_repo.find_by_id(vehicle_id)
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found"
        )
    
    # Check permissions
    owner_id = None
    if current_user.role == UserRole.OWNER:
        if vehicle.owner_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update this vehicle"
            )
        owner_id = current_user.id
    
    # Check if vehicle number is being changed and already exists
    if vehicle_updates.vehicle_number and vehicle_updates.vehicle_number != vehicle.vehicle_number:
        existing_vehicle = await vehicle_repo.find_by_vehicle_number(vehicle_updates.vehicle_number)
        if existing_vehicle:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Vehicle number already registered"
            )
    
    # Update vehicle
    update_data = vehicle_updates.dict(exclude_unset=True)
    if update_data:
        success = await vehicle_repo.update_vehicle(vehicle_id, update_data, owner_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to update vehicle"
            )
    
    # Return updated vehicle
    updated_vehicle = await vehicle_repo.find_by_id(vehicle_id)
    owner = await user_repo.find_by_id(updated_vehicle.owner_id)
    vehicle_response = VehicleResponse(**updated_vehicle.dict())
    vehicle_response.owner_name = owner.full_name if owner else None
    
    return vehicle_response

@router.delete("/{vehicle_id}")
async def delete_vehicle(
    vehicle_id: str,
    current_user: User = Depends(require_roles([UserRole.OWNER, UserRole.ADMIN])),
    db: AsyncIOMotorDatabase = None
):
    """Delete vehicle (soft delete by setting status to inactive)"""
    vehicle_repo = VehicleRepository(db)
    
    vehicle = await vehicle_repo.find_by_id(vehicle_id)
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found"
        )
    
    # Check permissions
    if current_user.role == UserRole.OWNER and vehicle.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this vehicle"
        )
    
    # Soft delete by updating status
    success = await vehicle_repo.update_vehicle(vehicle_id, {"status": VehicleStatus.INACTIVE.value})
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to delete vehicle"
        )
    
    return {"message": "Vehicle deleted successfully"}

@router.get("/owner/{owner_id}", response_model=List[VehicleResponse])
async def get_vehicles_by_owner(
    owner_id: str,
    status: Optional[VehicleStatus] = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncIOMotorDatabase = None
):
    """Get all vehicles owned by a specific owner"""
    vehicle_repo = VehicleRepository(db)
    user_repo = UserRepository(db)
    
    # Check permissions - users can only view their own vehicles (except admins)
    if current_user.role != UserRole.ADMIN and current_user.id != owner_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view these vehicles"
        )
    
    vehicles = await vehicle_repo.find_by_owner(owner_id, status)
    
    # Enrich with owner details
    owner = await user_repo.find_by_id(owner_id)
    vehicle_responses = []
    for vehicle in vehicles:
        vehicle_response = VehicleResponse(**vehicle.dict())
        vehicle_response.owner_name = owner.full_name if owner else None
        vehicle_responses.append(vehicle_response)
    
    return vehicle_responses

@router.get("/maintenance/due", response_model=List[VehicleResponse])
async def get_vehicles_needing_maintenance(
    current_user: User = Depends(require_roles([UserRole.OWNER, UserRole.ADMIN])),
    db: AsyncIOMotorDatabase = None
):
    """Get vehicles that need maintenance (expiring documents)"""
    vehicle_repo = VehicleRepository(db)
    user_repo = UserRepository(db)
    
    vehicles = await vehicle_repo.get_vehicles_needing_maintenance()
    
    # Filter by owner if not admin
    if current_user.role == UserRole.OWNER:
        vehicles = [v for v in vehicles if v.owner_id == current_user.id]
    
    # Enrich with owner details
    vehicle_responses = []
    for vehicle in vehicles:
        owner = await user_repo.find_by_id(vehicle.owner_id)
        vehicle_response = VehicleResponse(**vehicle.dict())
        vehicle_response.owner_name = owner.full_name if owner else None
        vehicle_responses.append(vehicle_response)
    
    return vehicle_responses