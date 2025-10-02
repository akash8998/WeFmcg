from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user_id: str
    role: str
    
class TokenData(BaseModel):
    user_id: Optional[str] = None
    username: Optional[str] = None
    role: Optional[str] = None
    
class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: dict  # User details
    
class PasswordReset(BaseModel):
    email: str
    
class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str
    
class ChangePassword(BaseModel):
    current_password: str
    new_password: str