"""档案相关API端点 - DB v1.3"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from uuid import UUID
import uuid
import logging

from app.core.database import get_db
from app.schemas.profile import (
    CurrentProfileCreate,
    FutureProfileCreate,
    ProfileResponse,
    FutureProfileResponse,
    FutureProfileCreatedItem
)
from app.models.user import User
from app.models.profile import CurrentProfile, FutureProfile
from app.core.config import settings

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/current", response_model=ProfileResponse)
async def create_current_profile(
    profile: CurrentProfileCreate,
    user_id: str = Query(..., description="用户UUID"),
    db: Session = Depends(get_db)
):
    """
    F2.1: 提交当前档案 (v1.3 重构)
    
    - 存储4部分问卷到 current_profiles 表的4个独立JSONB字段
    - 用户状态保持为 ONBOARDING (等待 F2.2)
    """
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user_id")
    
    # 检查用户是否存在
    user = db.query(User).filter(User.id == user_uuid).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # 检查是否已经存在 current_profile
    existing_profile = db.query(CurrentProfile).filter(
        CurrentProfile.user_id == user_uuid
    ).first()
    
    if existing_profile:
        raise HTTPException(
            status_code=400, 
            detail={
                "code": "PROFILE_ALREADY_EXISTS",
                "message": "当前档案已存在，无法重复创建"
            }
        )
    
    try:
        # v1.3: 创建 current_profile (4个独立JSONB字段)
        new_profile = CurrentProfile(
            id=uuid.uuid4(),
            user_id=user_uuid,
            demo_data=profile.demo_data.model_dump(),
            vals_data=profile.vals_data.model_dump(),
            bfi_data=profile.bfi_data.model_dump(),
            story_data=profile.story_data.model_dump()
        )
        db.add(new_profile)
        
        # 注意: 用户状态仍为 ONBOARDING，等待 F2.2
        
        db.commit()
        db.refresh(new_profile)
        
        logger.info(f"Current profile created for user {user_id}")
        
        return ProfileResponse(status="CURRENT_PROFILE_SAVED")
        
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to create current profile: {e}")
        raise HTTPException(status_code=500, detail="Failed to create profile")


@router.post("/future", response_model=FutureProfileResponse)
async def create_future_profiles(
    data: FutureProfileCreate,
    user_id: str = Query(..., description="用户UUID"),
    db: Session = Depends(get_db)
):
    """
    F2.2: 创建未来档案 (v1.3 重构)
    
    - 支持批量创建 (最多3个)
    - V1核心妥协: API层同步拼接3个字段生成 profile_description
    - 向量化 profile_description
    - 更新用户状态为 ACTIVE
    """
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user_id")
    
    # 检查用户是否存在
    user = db.query(User).filter(User.id == user_uuid).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # 检查当前档案是否存在
    current_profile = db.query(CurrentProfile).filter(
        CurrentProfile.user_id == user_uuid
    ).first()
    
    if not current_profile:
        raise HTTPException(
            status_code=400, 
            detail="必须先完成当前档案 (F2.1)"
        )
    
    # 检查未来档案数量限制
    existing_count = db.query(FutureProfile).filter(
        FutureProfile.user_id == user_uuid
    ).count()
    
    total_count = existing_count + len(data.profiles)
    
    if total_count > settings.MAX_FUTURE_PROFILES:
        raise HTTPException(
            status_code=403,
            detail={
                "code": "PROFILE_LIMIT_EXCEEDED",
                "message": f"最多只能创建{settings.MAX_FUTURE_PROFILES}个未来档案",
                "max_allowed": settings.MAX_FUTURE_PROFILES,
                "current_count": existing_count
            }
        )
    
    try:
        created_profiles = []
        
        # 遍历所有未来档案
        for profile_item in data.profiles:
            # ⚠️ V1 核心妥协: 同步拼接3个字段
            profile_description = f"""
# 价值观 (Values)
{profile_item.future_values}

# 愿景 (Vision)
{profile_item.future_vision}

# 障碍 (Obstacles)
{profile_item.future_obstacles}
""".strip()
            
            # 创建未来档案记录
            new_profile = FutureProfile(
                id=uuid.uuid4(),
                user_id=user_uuid,
                profile_name=profile_item.profile_name,
                future_values=profile_item.future_values,
                future_vision=profile_item.future_vision,
                future_obstacles=profile_item.future_obstacles,
                profile_description=profile_description  # ← P1 AI将读这个字段
            )
            db.add(new_profile)
            db.flush()  # 获取ID，但不提交
            
            # 向量化 profile_description
            try:
                from app.services.vector_service import vector_service
                vector_service.store_vector(
                    db=db,
                    user_id=user_uuid,
                    text=profile_description,
                    doc_type='FUTURE_PROFILE',
                    source_doc_id=new_profile.id,
                    future_profile_id=new_profile.id
                )
            except Exception as e:
                # 向量化失败不阻塞流程
                logger.error(f"Failed to vectorize future profile {new_profile.id}: {e}")
            
            created_profiles.append(
                FutureProfileCreatedItem(
                    future_profile_id=new_profile.id,
                    profile_name=new_profile.profile_name
                )
            )
        
        # 更新用户状态为 ACTIVE
        user.status = 'ACTIVE'
        
        db.commit()
        
        logger.info(f"Created {len(created_profiles)} future profiles for user {user_id}")
        
        return FutureProfileResponse(
            status="ACTIVE",
            user_id=user_uuid,
            created_profiles=created_profiles
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to create future profiles: {e}")
        raise HTTPException(status_code=500, detail="Failed to create future profiles")

