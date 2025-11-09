"""档案相关Schema - DB v1.3"""

from pydantic import BaseModel, Field, validator
from typing import Dict, Any, List, Optional
from uuid import UUID

from app.core.config import settings


# ============= F2.1 当前档案 Schema (v1.3) =============

class DemoData(BaseModel):
    """基本信息 (v1.3)"""
    name: str = Field(..., min_length=1, max_length=50)
    age: int = Field(..., ge=18, le=100)
    status: str = Field(..., min_length=1, max_length=100)
    field: str = Field(..., min_length=1, max_length=100)
    interests: List[str] = Field(..., min_items=0, max_items=10)
    location: str = Field(..., min_length=1, max_length=100)
    future_location: str = Field(..., min_length=1, max_length=100)


class ValsData(BaseModel):
    """价值观数据 PVQ-10 (v1.3)"""
    self_direction: int = Field(..., ge=1, le=7, description="自主性")
    stimulation: int = Field(..., ge=1, le=7, description="刺激性")
    hedonism: int = Field(..., ge=1, le=7, description="享乐主义")
    achievement: int = Field(..., ge=1, le=7, description="成就")
    power: int = Field(..., ge=1, le=7, description="权力")
    security: int = Field(..., ge=1, le=7, description="安全")
    conformity: int = Field(..., ge=1, le=7, description="顺从")
    tradition: int = Field(..., ge=1, le=7, description="传统")
    benevolence: int = Field(..., ge=1, le=7, description="仁慈")
    universalism: int = Field(..., ge=1, le=7, description="普世")


class BFIData(BaseModel):
    """人格特质数据 BFI-10 (v1.3)"""
    extraversion: float = Field(..., ge=1.0, le=5.0, description="外向性")
    agreeableness: float = Field(..., ge=1.0, le=5.0, description="宜人性")
    conscientiousness: float = Field(..., ge=1.0, le=5.0, description="尽责性")
    neuroticism: float = Field(..., ge=1.0, le=5.0, description="神经质")
    openness: float = Field(..., ge=1.0, le=5.0, description="开放性")


class StoryData(BaseModel):
    """生命故事数据 (v1.3)"""
    proud_moment: str = Field(..., min_length=50, max_length=2000)
    turning_point: str = Field(..., min_length=50, max_length=2000)
    difficult_moment: str = Field(..., min_length=50, max_length=2000)


class CurrentProfileCreate(BaseModel):
    """F2.1: 创建当前档案 (v1.3)"""
    demo_data: DemoData
    vals_data: ValsData
    bfi_data: BFIData
    story_data: StoryData


# ============= F2.2 未来档案 Schema (v1.3) =============

class FutureProfileItem(BaseModel):
    """单个未来档案 (v1.3)"""
    profile_name: str = Field(..., min_length=1, max_length=100)
    future_values: str = Field(
        ..., 
        min_length=50, 
        max_length=2000,
        description="价值观：你希望这个未来职业能够带给你什么？"
    )
    future_vision: str = Field(
        ..., 
        min_length=50, 
        max_length=2000,
        description="愿景：你理想的工作状态是什么样的？"
    )
    future_obstacles: str = Field(
        ..., 
        min_length=50, 
        max_length=2000,
        description="障碍：你担心什么可能阻碍你实现这个未来？"
    )


class FutureProfileCreate(BaseModel):
    """F2.2: 创建未来档案 (v1.3)"""
    profiles: List[FutureProfileItem] = Field(
        ..., 
        min_items=1, 
        max_items=settings.MAX_FUTURE_PROFILES
    )


# ============= 响应 Schema =============

class ProfileResponse(BaseModel):
    """档案创建响应"""
    status: str
    future_profile_id: Optional[UUID] = None
    
    class Config:
        from_attributes = True


class FutureProfileCreatedItem(BaseModel):
    """已创建的未来档案项"""
    future_profile_id: UUID
    profile_name: str


class FutureProfileResponse(BaseModel):
    """F2.2 响应 (v1.3)"""
    status: str  # "ACTIVE"
    user_id: UUID
    created_profiles: List[FutureProfileCreatedItem]

