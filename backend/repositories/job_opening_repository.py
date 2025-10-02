from typing import Optional, List, Dict, Any
from motor.motor_asyncio import AsyncIOMotorDatabase
from .base_repository import BaseRepository
from entities.job_opening import JobOpening, JobStatus, JobPriority, JobRole, JobType

class JobOpeningRepository(BaseRepository):
    def __init__(self, db: AsyncIOMotorDatabase):
        super().__init__(db.job_openings)
        self.db = db
    
    async def create_job(self, job_opening: JobOpening) -> JobOpening:
        """Create a new job opening"""
        job_dict = job_opening.dict()
        created_job = await self.create(job_dict)
        return JobOpening(**created_job)
    
    async def find_by_id(self, job_id: str) -> Optional[JobOpening]:
        """Find job opening by ID"""
        job_data = await super().find_by_id(job_id)
        return JobOpening(**job_data) if job_data else None
    
    async def find_by_company(self, company_id: str, status: Optional[JobStatus] = None, limit: int = 100) -> List[JobOpening]:
        """Find job openings by company"""
        filters = {"company_id": company_id}
        if status:
            filters["status"] = status.value
        
        jobs_data = await self.find_many(filters, limit=limit, sort=[("created_at", -1)])
        return [JobOpening(**data) for data in jobs_data]
    
    async def find_active_jobs(self, limit: int = 100, skip: int = 0) -> List[JobOpening]:
        """Find all active job openings"""
        jobs_data = await self.find_many(
            {"status": JobStatus.ACTIVE.value}, 
            limit=limit, 
            skip=skip,
            sort=[("priority", -1), ("created_at", -1)]
        )
        return [JobOpening(**data) for data in jobs_data]
    
    async def search_jobs(self, 
                         title: Optional[str] = None,
                         location: Optional[str] = None,
                         job_role: Optional[JobRole] = None,
                         job_type: Optional[JobType] = None,
                         limit: int = 100) -> List[JobOpening]:
        """Search job openings"""
        query = {"status": JobStatus.ACTIVE.value}
        
        if title:
            query["$or"] = [
                {"title": {"$regex": title, "$options": "i"}},
                {"description": {"$regex": title, "$options": "i"}},
                {"required_skills": {"$regex": title, "$options": "i"}}
            ]
        
        if location:
            query["location"] = {"$regex": location, "$options": "i"}
        
        if job_role:
            query["job_role"] = job_role.value
        
        if job_type:
            query["job_type"] = job_type.value
        
        jobs_data = await self.find_many(query, limit=limit, sort=[("created_at", -1)])
        return [JobOpening(**data) for data in jobs_data]
    
    async def update_job(self, job_id: str, updates: dict, company_id: str = None) -> bool:
        """Update job opening"""
        from datetime import datetime
        updates["updated_at"] = datetime.utcnow()
        
        # If status is being changed to ACTIVE, set published_at
        if "status" in updates and updates["status"] == JobStatus.ACTIVE.value:
            updates["published_at"] = datetime.utcnow()
        
        # If status is being changed to CLOSED, set closed_at
        if "status" in updates and updates["status"] == JobStatus.CLOSED.value:
            updates["closed_at"] = datetime.utcnow()
        
        filters = {"id": job_id}
        if company_id:
            filters["company_id"] = company_id
        
        result = await self.collection.update_one(filters, {"$set": updates})
        return result.modified_count > 0
    
    async def increment_views(self, job_id: str) -> bool:
        """Increment job view count"""
        result = await self.collection.update_one(
            {"id": job_id},
            {"$inc": {"views_count": 1}}
        )
        return result.modified_count > 0
    
    async def increment_applications(self, job_id: str) -> bool:
        """Increment job application count"""
        result = await self.collection.update_one(
            {"id": job_id},
            {"$inc": {"applications_count": 1}}
        )
        return result.modified_count > 0
    
    async def get_job_stats(self, company_id: str = None) -> Dict[str, int]:
        """Get job statistics"""
        match_stage = {}
        if company_id:
            match_stage["company_id"] = company_id
        
        pipeline = [
            {"$match": match_stage} if match_stage else {"$match": {}},
            {
                "$group": {
                    "_id": None,
                    "total_jobs": {"$sum": 1},
                    "active_jobs": {
                        "$sum": {"$cond": [{"$eq": ["$status", JobStatus.ACTIVE.value]}, 1, 0]}
                    },
                    "draft_jobs": {
                        "$sum": {"$cond": [{"$eq": ["$status", JobStatus.DRAFT.value]}, 1, 0]}
                    },
                    "closed_jobs": {
                        "$sum": {"$cond": [{"$eq": ["$status", JobStatus.CLOSED.value]}, 1, 0]}
                    },
                    "total_applications": {"$sum": "$applications_count"},
                    "total_views": {"$sum": "$views_count"}
                }
            }
        ]
        
        result = await self.aggregate(pipeline)
        if result:
            stats = result[0]
            return {
                "total_jobs": stats.get("total_jobs", 0),
                "active_jobs": stats.get("active_jobs", 0),
                "draft_jobs": stats.get("draft_jobs", 0),
                "closed_jobs": stats.get("closed_jobs", 0),
                "total_applications": stats.get("total_applications", 0),
                "total_views": stats.get("total_views", 0)
            }
        
        return {
            "total_jobs": 0,
            "active_jobs": 0,
            "draft_jobs": 0,
            "closed_jobs": 0,
            "total_applications": 0,
            "total_views": 0
        }
    
    async def get_trending_jobs(self, limit: int = 10) -> List[JobOpening]:
        """Get trending jobs based on views and applications"""
        jobs_data = await self.find_many(
            {"status": JobStatus.ACTIVE.value},
            limit=limit,
            sort=[("views_count", -1), ("applications_count", -1), ("created_at", -1)]
        )
        return [JobOpening(**data) for data in jobs_data]