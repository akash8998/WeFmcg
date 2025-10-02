from typing import Optional, List
from motor.motor_asyncio import AsyncIOMotorDatabase
from .base_repository import BaseRepository
from models.feedback import Feedback, FeedbackType, FeedbackStatus

class FeedbackRepository(BaseRepository):
    def __init__(self, db: AsyncIOMotorDatabase):
        super().__init__(db.feedback)
        self.db = db
    
    async def create_feedback(self, feedback: Feedback) -> Feedback:
        """Create new feedback"""
        feedback_dict = feedback.dict()
        created_feedback = await self.create(feedback_dict)
        return Feedback(**created_feedback)
    
    async def find_by_id(self, feedback_id: str) -> Optional[Feedback]:
        """Find feedback by ID"""
        feedback_data = await super().find_by_id(feedback_id)
        return Feedback(**feedback_data) if feedback_data else None
    
    async def find_by_shop(self, shop_id: str, feedback_type: Optional[FeedbackType] = None, limit: int = 100) -> List[Feedback]:
        """Find feedback for a specific shop"""
        filters = {"shop_id": shop_id}
        if feedback_type:
            filters["feedback_type"] = feedback_type.value
        
        feedback_data = await self.find_many(filters, limit=limit, sort=[("created_at", -1)])
        return [Feedback(**data) for data in feedback_data]
    
    async def find_by_reviewer(self, reviewer_id: str, limit: int = 100) -> List[Feedback]:
        """Find feedback by reviewer (owner)"""
        feedback_data = await self.find_many({"reviewer_id": reviewer_id}, limit=limit, sort=[("created_at", -1)])
        return [Feedback(**data) for data in feedback_data]
    
    async def count_negative_feedback(self, shop_id: str) -> int:
        """Count negative feedback for a shop"""
        return await self.count({
            "shop_id": shop_id,
            "feedback_type": FeedbackType.NEGATIVE.value,
            "status": FeedbackStatus.ACTIVE.value
        })
    
    async def get_shop_feedback_stats(self, shop_id: str) -> dict:
        """Get comprehensive feedback statistics for a shop"""
        pipeline = [
            {"$match": {"shop_id": shop_id, "status": FeedbackStatus.ACTIVE.value}},
            {
                "$group": {
                    "_id": None,
                    "total_count": {"$sum": 1},
                    "negative_count": {
                        "$sum": {
                            "$cond": [{"$eq": ["$feedback_type", FeedbackType.NEGATIVE.value]}, 1, 0]
                        }
                    },
                    "positive_count": {
                        "$sum": {
                            "$cond": [{"$eq": ["$feedback_type", FeedbackType.POSITIVE.value]}, 1, 0]
                        }
                    },
                    "average_rating": {"$avg": "$rating"}
                }
            }
        ]
        
        result = await self.aggregate(pipeline)
        if result:
            stats = result[0]
            return {
                "total_count": stats.get("total_count", 0),
                "negative_count": stats.get("negative_count", 0),
                "positive_count": stats.get("positive_count", 0),
                "average_rating": round(stats.get("average_rating", 0.0), 2)
            }
        
        return {
            "total_count": 0,
            "negative_count": 0,
            "positive_count": 0,
            "average_rating": 0.0
        }
    
    async def update_feedback(self, feedback_id: str, updates: dict, reviewer_id: str = None) -> bool:
        """Update feedback"""
        from datetime import datetime
        updates["updated_at"] = datetime.utcnow()
        
        filters = {"id": feedback_id}
        if reviewer_id:
            filters["reviewer_id"] = reviewer_id
        
        result = await self.collection.update_one(filters, {"$set": updates})
        return result.modified_count > 0
    
    async def get_recent_feedback(self, limit: int = 50) -> List[Feedback]:
        """Get recent feedback across all shops"""
        feedback_data = await self.find_many({}, limit=limit, sort=[("created_at", -1)])
        return [Feedback(**data) for data in feedback_data]
    
    async def get_feedback_by_status(self, status: FeedbackStatus, limit: int = 100) -> List[Feedback]:
        """Get feedback by status"""
        feedback_data = await self.find_many({"status": status.value}, limit=limit, sort=[("created_at", -1)])
        return [Feedback(**data) for data in feedback_data]