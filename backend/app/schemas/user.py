"""用户相关Schema"""

from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID


class UserInit(BaseModel):
    """用户初始化请求"""
    anonymous_user_id: Optional[str] = Field(None, description="匿名用户ID (UUID)")


class UserResponse(BaseModel):
    """用户响应"""
    user_id: UUID
    status: str  # ONBOARDING | ACTIVE
    
    class Config:
        from_attributes = True

