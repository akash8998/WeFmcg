from typing import Optional, List, Dict, Any, Tuple
from motor.motor_asyncio import AsyncIOMotorCollection
from pymongo import ASCENDING, DESCENDING
from bson import ObjectId
import logging

logger = logging.getLogger(__name__)

class BaseRepository:
    def __init__(self, collection: AsyncIOMotorCollection):
        self.collection = collection
    
    async def create(self, document: dict) -> dict:
        """Create a new document"""
        try:
            result = await self.collection.insert_one(document)
            document["_id"] = str(result.inserted_id)
            return document
        except Exception as e:
            logger.error(f"Error creating document: {e}")
            raise
    
    async def find_by_id(self, doc_id: str) -> Optional[dict]:
        """Find document by ID"""
        try:
            document = await self.collection.find_one({"id": doc_id})
            if document:
                document["_id"] = str(document["_id"])
            return document
        except Exception as e:
            logger.error(f"Error finding document by ID {doc_id}: {e}")
            raise
    
    async def find_one(self, filters: dict) -> Optional[dict]:
        """Find one document by filters"""
        try:
            document = await self.collection.find_one(filters)
            if document:
                document["_id"] = str(document["_id"])
            return document
        except Exception as e:
            logger.error(f"Error finding document with filters {filters}: {e}")
            raise
    
    async def find_many(self, filters: dict = None, limit: int = 100, skip: int = 0, sort: List[Tuple[str, int]] = None) -> List[dict]:
        """Find multiple documents"""
        try:
            if filters is None:
                filters = {}
            
            cursor = self.collection.find(filters)
            
            if sort:
                cursor = cursor.sort(sort)
            
            if skip > 0:
                cursor = cursor.skip(skip)
            
            if limit > 0:
                cursor = cursor.limit(limit)
            
            documents = await cursor.to_list(length=limit)
            
            for doc in documents:
                doc["_id"] = str(doc["_id"])
            
            return documents
        except Exception as e:
            logger.error(f"Error finding documents with filters {filters}: {e}")
            raise
    
    async def update(self, doc_id: str, updates: dict, user_id: str = None) -> bool:
        """Update document by ID"""
        try:
            filters = {"id": doc_id}
            if user_id:
                filters["user_id"] = user_id
            
            result = await self.collection.update_one(
                filters,
                {"$set": updates}
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error updating document {doc_id}: {e}")
            raise
    
    async def delete(self, doc_id: str, user_id: str = None) -> bool:
        """Delete document by ID"""
        try:
            filters = {"id": doc_id}
            if user_id:
                filters["user_id"] = user_id
            
            result = await self.collection.delete_one(filters)
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"Error deleting document {doc_id}: {e}")
            raise
    
    async def count(self, filters: dict = None) -> int:
        """Count documents matching filters"""
        try:
            if filters is None:
                filters = {}
            return await self.collection.count_documents(filters)
        except Exception as e:
            logger.error(f"Error counting documents with filters {filters}: {e}")
            raise
    
    async def aggregate(self, pipeline: List[dict]) -> List[dict]:
        """Run aggregation pipeline"""
        try:
            cursor = self.collection.aggregate(pipeline)
            documents = await cursor.to_list(length=None)
            
            for doc in documents:
                if "_id" in doc:
                    doc["_id"] = str(doc["_id"])
            
            return documents
        except Exception as e:
            logger.error(f"Error running aggregation: {e}")
            raise