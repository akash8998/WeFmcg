from typing import Optional, List
from motor.motor_asyncio import AsyncIOMotorDatabase
from .base_repository import BaseRepository
from models.user import User, UserRole, UserStatus

class UserRepository(BaseRepository):
    def __init__(self, db: AsyncIOMotorDatabase):
        super().__init__(db.users)
        self.db = db
    
    async def create_user(self, user: User) -> User:
        """Create a new user"""
        user_dict = user.dict()
        created_user = await self.create(user_dict)
        return User(**created_user)
    
    async def find_by_username(self, username: str) -> Optional[User]:
        """Find user by username"""
        user_data = await self.find_one({"username": username})
        return User(**user_data) if user_data else None
    
    async def find_by_email(self, email: str) -> Optional[User]:
        """Find user by email"""
        user_data = await self.find_one({"email": email})
        return User(**user_data) if user_data else None
    
    async def find_by_id(self, user_id: str) -> Optional[User]:
        """Find user by ID"""
        user_data = await super().find_by_id(user_id)
        return User(**user_data) if user_data else None
    
    async def find_by_role(self, role: UserRole, status: Optional[UserStatus] = None, limit: int = 100) -> List[User]:
        """Find users by role and optionally status"""
        filters = {"role": role.value}
        if status:
            filters["status"] = status.value
        
        users_data = await self.find_many(filters, limit=limit)
        return [User(**user_data) for user_data in users_data]
    
    async def update_user(self, user_id: str, updates: dict) -> bool:
        """Update user information"""
        from datetime import datetime
        updates["updated_at"] = datetime.utcnow()
        return await self.update(user_id, updates)
    
    async def update_last_login(self, user_id: str) -> bool:
        """Update user's last login timestamp"""
        from datetime import datetime
        return await self.update(user_id, {"last_login": datetime.utcnow()})
    
    async def get_all_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Get all users with pagination"""
        users_data = await self.find_many({}, skip=skip, limit=limit, sort=[("created_at", -1)])
        return [User(**user_data) for user_data in users_data]
    
    async def search_users(self, query: str, role: Optional[UserRole] = None, limit: int = 50) -> List[User]:
        """Search users by name, username, or email"""
        filters = {
            "$or": [
                {"full_name": {"$regex": query, "$options": "i"}},
                {"username": {"$regex": query, "$options": "i"}},
                {"email": {"$regex": query, "$options": "i"}},
                {"company_name": {"$regex": query, "$options": "i"}}
            ]
        }
        
        if role:
            filters["role"] = role.value
        
        users_data = await self.find_many(filters, limit=limit)
        return [User(**user_data) for user_data in users_data]