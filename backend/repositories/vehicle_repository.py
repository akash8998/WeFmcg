from typing import Optional, List
from motor.motor_asyncio import AsyncIOMotorDatabase
from .base_repository import BaseRepository
from models.vehicle import Vehicle, VehicleStatus, VehicleType

class VehicleRepository(BaseRepository):
    def __init__(self, db: AsyncIOMotorDatabase):
        super().__init__(db.vehicles)
        self.db = db
    
    async def create_vehicle(self, vehicle: Vehicle) -> Vehicle:
        """Create new vehicle"""
        vehicle_dict = vehicle.dict()
        created_vehicle = await self.create(vehicle_dict)
        return Vehicle(**created_vehicle)
    
    async def find_by_id(self, vehicle_id: str) -> Optional[Vehicle]:
        """Find vehicle by ID"""
        vehicle_data = await super().find_by_id(vehicle_id)
        return Vehicle(**vehicle_data) if vehicle_data else None
    
    async def find_by_owner(self, owner_id: str, status: Optional[VehicleStatus] = None, limit: int = 100) -> List[Vehicle]:
        """Find vehicles by owner"""
        filters = {"owner_id": owner_id}
        if status:
            filters["status"] = status.value
        
        vehicles_data = await self.find_many(filters, limit=limit, sort=[("created_at", -1)])
        return [Vehicle(**data) for data in vehicles_data]
    
    async def find_by_vehicle_number(self, vehicle_number: str) -> Optional[Vehicle]:
        """Find vehicle by vehicle number"""
        vehicle_data = await self.find_one({"vehicle_number": vehicle_number})
        return Vehicle(**vehicle_data) if vehicle_data else None
    
    async def find_by_type(self, vehicle_type: VehicleType, city: str = None, limit: int = 100) -> List[Vehicle]:
        """Find vehicles by type and optionally location"""
        filters = {"vehicle_type": vehicle_type.value, "status": VehicleStatus.ACTIVE.value}
        if city:
            filters["current_location"] = {"$regex": city, "$options": "i"}
        
        vehicles_data = await self.find_many(filters, limit=limit)
        return [Vehicle(**data) for data in vehicles_data]
    
    async def update_vehicle(self, vehicle_id: str, updates: dict, owner_id: str = None) -> bool:
        """Update vehicle information"""
        from datetime import datetime
        updates["updated_at"] = datetime.utcnow()
        
        filters = {"id": vehicle_id}
        if owner_id:
            filters["owner_id"] = owner_id
        
        result = await self.collection.update_one(filters, {"$set": updates})
        return result.modified_count > 0
    
    async def get_vehicles_needing_maintenance(self) -> List[Vehicle]:
        """Get vehicles that need maintenance (expired documents)"""
        from datetime import datetime, timedelta
        
        # Check for vehicles with documents expiring in next 30 days
        thirty_days_from_now = datetime.utcnow() + timedelta(days=30)
        
        pipeline = [
            {
                "$match": {
                    "status": VehicleStatus.ACTIVE.value,
                    "$or": [
                        {"license_expiry": {"$lte": thirty_days_from_now}},
                        {"insurance_expiry": {"$lte": thirty_days_from_now}},
                        {"puc_expiry": {"$lte": thirty_days_from_now}}
                    ]
                }
            }
        ]
        
        vehicles_data = await self.aggregate(pipeline)
        return [Vehicle(**data) for data in vehicles_data]
    
    async def search_vehicles(self, query: str, owner_id: str = None, limit: int = 50) -> List[Vehicle]:
        """Search vehicles by number, make, model, or driver name"""
        filters = {
            "$or": [
                {"vehicle_number": {"$regex": query, "$options": "i"}},
                {"make": {"$regex": query, "$options": "i"}},
                {"model": {"$regex": query, "$options": "i"}},
                {"driver_name": {"$regex": query, "$options": "i"}}
            ]
        }
        
        if owner_id:
            filters["owner_id"] = owner_id
        
        vehicles_data = await self.find_many(filters, limit=limit)
        return [Vehicle(**data) for data in vehicles_data]
    
    async def get_all_vehicles(self, skip: int = 0, limit: int = 100) -> List[Vehicle]:
        """Get all vehicles with pagination"""
        vehicles_data = await self.find_many({}, skip=skip, limit=limit, sort=[("created_at", -1)])
        return [Vehicle(**data) for data in vehicles_data]