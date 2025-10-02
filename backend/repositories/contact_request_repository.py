from typing import Optional, List
from motor.motor_asyncio import AsyncIOMotorDatabase
from .base_repository import BaseRepository
from models.contact_request import ContactRequest, RequestStatus

class ContactRequestRepository(BaseRepository):
    def __init__(self, db: AsyncIOMotorDatabase):
        super().__init__(db.contact_requests)
        self.db = db
    
    async def create_request(self, contact_request: ContactRequest) -> ContactRequest:
        """Create new contact request"""
        request_dict = contact_request.dict()
        created_request = await self.create(request_dict)
        return ContactRequest(**created_request)
    
    async def find_by_id(self, request_id: str) -> Optional[ContactRequest]:
        """Find contact request by ID"""
        request_data = await super().find_by_id(request_id)
        return ContactRequest(**request_data) if request_data else None
    
    async def find_by_company(self, company_id: str, status: Optional[RequestStatus] = None, limit: int = 100) -> List[ContactRequest]:
        """Find contact requests by company"""
        filters = {"company_id": company_id}
        if status:
            filters["status"] = status.value
        
        requests_data = await self.find_many(filters, limit=limit, sort=[("created_at", -1)])
        return [ContactRequest(**data) for data in requests_data]
    
    async def find_by_owner(self, owner_id: str, status: Optional[RequestStatus] = None, limit: int = 100) -> List[ContactRequest]:
        """Find contact requests for an owner"""
        filters = {"owner_id": owner_id}
        if status:
            filters["status"] = status.value
        
        requests_data = await self.find_many(filters, limit=limit, sort=[("created_at", -1)])
        return [ContactRequest(**data) for data in requests_data]
    
    async def update_request(self, request_id: str, updates: dict) -> bool:
        """Update contact request"""
        from datetime import datetime
        
        # Add responded_at timestamp if status is being updated to approved/rejected
        if "status" in updates and updates["status"] in [RequestStatus.APPROVED.value, RequestStatus.REJECTED.value]:
            updates["responded_at"] = datetime.utcnow()
        
        return await self.update(request_id, updates)
    
    async def get_pending_requests(self, owner_id: str = None, limit: int = 100) -> List[ContactRequest]:
        """Get all pending requests or for specific owner"""
        filters = {"status": RequestStatus.PENDING.value}
        if owner_id:
            filters["owner_id"] = owner_id
        
        requests_data = await self.find_many(filters, limit=limit, sort=[("created_at", -1)])
        return [ContactRequest(**data) for data in requests_data]
    
    async def count_pending_for_owner(self, owner_id: str) -> int:
        """Count pending requests for an owner"""
        return await self.count({
            "owner_id": owner_id,
            "status": RequestStatus.PENDING.value
        })
    
    async def get_recent_requests(self, limit: int = 50) -> List[ContactRequest]:
        """Get recent contact requests across all users"""
        requests_data = await self.find_many({}, limit=limit, sort=[("created_at", -1)])
        return [ContactRequest(**data) for data in requests_data]