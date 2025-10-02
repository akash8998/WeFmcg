from typing import Optional, List, Dict, Any
from motor.motor_asyncio import AsyncIOMotorDatabase
from .base_repository import BaseRepository
from entities.candidate import Candidate, CandidateSearchFilters, JobRole, ExperienceLevel, Availability, CandidateStatus

class CandidateRepository(BaseRepository):
    def __init__(self, db: AsyncIOMotorDatabase):
        super().__init__(db.candidates)
        self.db = db
    
    async def create_candidate(self, candidate: Candidate) -> Candidate:
        """Create a new candidate"""
        candidate_dict = candidate.dict()
        created_candidate = await self.create(candidate_dict)
        return Candidate(**created_candidate)
    
    async def find_by_id(self, candidate_id: str) -> Optional[Candidate]:
        """Find candidate by ID"""
        candidate_data = await super().find_by_id(candidate_id)
        return Candidate(**candidate_data) if candidate_data else None
    
    async def find_by_email(self, email: str) -> Optional[Candidate]:
        """Find candidate by email"""
        candidate_data = await self.find_one({"email": email})
        return Candidate(**candidate_data) if candidate_data else None
    
    async def search_candidates(self, filters: CandidateSearchFilters) -> List[Candidate]:
        """Search candidates based on filters"""
        query = {"status": CandidateStatus.ACTIVE.value}
        
        # Add text search filters
        if filters.name:
            query["name"] = {"$regex": filters.name, "$options": "i"}
        
        if filters.job_title or filters.keyword:
            text_filters = []
            if filters.job_title:
                text_filters.extend([
                    {"work_experience.job_title": {"$regex": filters.job_title, "$options": "i"}},
                    {"target_role": {"$regex": filters.job_title, "$options": "i"}}
                ])
            if filters.keyword:
                text_filters.extend([
                    {"key_skills": {"$regex": filters.keyword, "$options": "i"}},
                    {"professional_summary": {"$regex": filters.keyword, "$options": "i"}},
                    {"work_experience.responsibilities": {"$regex": filters.keyword, "$options": "i"}}
                ])
            if text_filters:
                query["$or"] = text_filters
        
        # Add exact match filters
        if filters.location:
            query["$or"] = [
                {"current_location": {"$regex": filters.location, "$options": "i"}},
                {"target_location": {"$regex": filters.location, "$options": "i"}}
            ]
        
        if filters.job_role:
            query["target_role"] = filters.job_role.value
        
        if filters.experience_level:
            query["experience_level"] = filters.experience_level.value
        
        if filters.availability:
            query["availability"] = filters.availability.value
        
        if filters.key_skills:
            query["key_skills"] = {"$in": filters.key_skills}
        
        # Execute search
        candidates_data = await self.find_many(
            query, 
            limit=filters.limit, 
            skip=filters.skip,
            sort=[("updated_at", -1)]
        )
        
        return [Candidate(**data) for data in candidates_data]
    
    async def update_candidate(self, candidate_id: str, updates: dict) -> bool:
        """Update candidate information"""
        from datetime import datetime
        updates["updated_at"] = datetime.utcnow()
        return await self.update(candidate_id, updates)
    
    async def add_to_shortlist(self, candidate_id: str, owner_id: str) -> bool:
        """Add candidate to owner's shortlist"""
        result = await self.collection.update_one(
            {"id": candidate_id},
            {"$addToSet": {"shortlisted_by": owner_id}}
        )
        return result.modified_count > 0
    
    async def add_to_contacted(self, candidate_id: str, owner_id: str) -> bool:
        """Mark candidate as contacted by owner"""
        result = await self.collection.update_one(
            {"id": candidate_id},
            {"$addToSet": {"contacted_by": owner_id}}
        )
        return result.modified_count > 0
    
    async def get_shortlisted_candidates(self, owner_id: str, limit: int = 100) -> List[Candidate]:
        """Get candidates shortlisted by specific owner"""
        candidates_data = await self.find_many(
            {"shortlisted_by": owner_id}, 
            limit=limit,
            sort=[("updated_at", -1)]
        )
        return [Candidate(**data) for data in candidates_data]
    
    async def get_candidates_by_location(self, location: str, limit: int = 100) -> List[Candidate]:
        """Get candidates in a specific location"""
        query = {
            "status": CandidateStatus.ACTIVE.value,
            "$or": [
                {"current_location": {"$regex": location, "$options": "i"}},
                {"target_location": {"$regex": location, "$options": "i"}}
            ]
        }
        
        candidates_data = await self.find_many(query, limit=limit)
        return [Candidate(**data) for data in candidates_data]
    
    async def get_candidate_stats(self) -> Dict[str, int]:
        """Get candidate statistics"""
        pipeline = [
            {
                "$group": {
                    "_id": None,
                    "total_candidates": {"$sum": 1},
                    "active_candidates": {
                        "$sum": {"$cond": [{"$eq": ["$status", CandidateStatus.ACTIVE.value]}, 1, 0]}
                    },
                    "by_role": {
                        "$push": "$target_role"
                    },
                    "by_experience": {
                        "$push": "$experience_level"
                    }
                }
            }
        ]
        
        result = await self.aggregate(pipeline)
        if result:
            stats = result[0]
            return {
                "total_candidates": stats.get("total_candidates", 0),
                "active_candidates": stats.get("active_candidates", 0),
                "logistics_candidates": stats.get("by_role", []).count(JobRole.LOGISTICS.value),
                "sales_candidates": stats.get("by_role", []).count(JobRole.SALES.value),
                "experienced_candidates": len([exp for exp in stats.get("by_experience", []) if exp in [ExperienceLevel.SENIOR.value, ExperienceLevel.EXPERT.value]])
            }
        
        return {
            "total_candidates": 0,
            "active_candidates": 0,
            "logistics_candidates": 0,
            "sales_candidates": 0,
            "experienced_candidates": 0
        }