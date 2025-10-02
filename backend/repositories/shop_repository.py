from typing import Optional, List, Dict, Any
from motor.motor_asyncio import AsyncIOMotorDatabase
from .base_repository import BaseRepository
from models.shop import Shop, ShopStatus, ShopCategory

class ShopRepository(BaseRepository):
    def __init__(self, db: AsyncIOMotorDatabase):
        super().__init__(db.shops)
        self.db = db
    
    async def create_shop(self, shop: Shop) -> Shop:
        """Create a new shop"""
        shop_dict = shop.dict()
        created_shop = await self.create(shop_dict)
        return Shop(**created_shop)
    
    async def find_by_id(self, shop_id: str) -> Optional[Shop]:
        """Find shop by ID"""
        shop_data = await super().find_by_id(shop_id)
        return Shop(**shop_data) if shop_data else None
    
    async def find_by_owner(self, owner_id: str) -> List[Shop]:
        """Find shops by owner ID"""
        shops_data = await self.find_many({"owner_id": owner_id})
        return [Shop(**shop_data) for shop_data in shops_data]
    
    async def find_by_location(self, city: str, state: str = None, limit: int = 100) -> List[Shop]:
        """Find shops by location"""
        filters = {"city": {"$regex": city, "$options": "i"}}
        if state:
            filters["state"] = {"$regex": state, "$options": "i"}
        
        shops_data = await self.find_many(filters, limit=limit)
        return [Shop(**shop_data) for shop_data in shops_data]
    
    async def find_by_category(self, category: ShopCategory, city: str = None, limit: int = 100) -> List[Shop]:
        """Find shops by category and optionally city"""
        filters = {"category": category.value, "status": ShopStatus.ACTIVE.value}
        if city:
            filters["city"] = {"$regex": city, "$options": "i"}
        
        shops_data = await self.find_many(filters, limit=limit)
        return [Shop(**shop_data) for shop_data in shops_data]
    
    async def update_shop(self, shop_id: str, updates: dict, owner_id: str = None) -> bool:
        """Update shop information"""
        from datetime import datetime
        updates["updated_at"] = datetime.utcnow()
        
        filters = {"id": shop_id}
        if owner_id:
            filters["owner_id"] = owner_id
        
        result = await self.collection.update_one(filters, {"$set": updates})
        return result.modified_count > 0
    
    async def update_feedback_stats(self, shop_id: str, negative_count: int, total_count: int, avg_rating: float) -> bool:
        """Update shop feedback statistics"""
        from datetime import datetime
        updates = {
            "negative_feedback_count": negative_count,
            "total_feedback_count": total_count,
            "average_rating": avg_rating,
            "updated_at": datetime.utcnow()
        }
        return await self.update(shop_id, updates)
    
    async def add_supplier(self, shop_id: str, supplier_id: str) -> bool:
        """Add supplier to shop's supplier list"""
        result = await self.collection.update_one(
            {"id": shop_id},
            {"$addToSet": {"supplier_ids": supplier_id}}
        )
        return result.modified_count > 0
    
    async def remove_supplier(self, shop_id: str, supplier_id: str) -> bool:
        """Remove supplier from shop's supplier list"""
        result = await self.collection.update_one(
            {"id": shop_id},
            {"$pull": {"supplier_ids": supplier_id}}
        )
        return result.modified_count > 0
    
    async def get_shops_with_high_negative_feedback(self, threshold: int = 5) -> List[Shop]:
        """Get shops with negative feedback count >= threshold"""
        shops_data = await self.find_many({"negative_feedback_count": {"$gte": threshold}})
        return [Shop(**shop_data) for shop_data in shops_data]
    
    async def search_shops(self, query: str, city: str = None, category: ShopCategory = None, limit: int = 50) -> List[Shop]:
        """Search shops by name, description, or other fields"""
        filters = {
            "$or": [
                {"name": {"$regex": query, "$options": "i"}},
                {"description": {"$regex": query, "$options": "i"}},
                {"address": {"$regex": query, "$options": "i"}}
            ],
            "status": ShopStatus.ACTIVE.value
        }
        
        if city:
            filters["city"] = {"$regex": city, "$options": "i"}
        
        if category:
            filters["category"] = category.value
        
        shops_data = await self.find_many(filters, limit=limit)
        return [Shop(**shop_data) for shop_data in shops_data]
    
    async def get_all_shops(self, skip: int = 0, limit: int = 100) -> List[Shop]:
        """Get all shops with pagination"""
        shops_data = await self.find_many({}, skip=skip, limit=limit, sort=[("created_at", -1)])
        return [Shop(**shop_data) for shop_data in shops_data]