"""用户相关API端点"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID
import uuid

from app.core.database import get_db
from app.schemas.user import UserInit, UserResponse
from app.models.user import User

router = APIRouter()


@router.post("/init", response_model=UserResponse)
async def initialize_user(
    user_init: UserInit,
    db: Session = Depends(get_db)
):
    """
    F1.1: 匿名用户初始化
    
    - 如果提供的 anonymous_user_id 存在，返回现有用户状态
    - 否则创建新用户
    """
    # 检查是否提供了有效的 user_id
    if user_init.anonymous_user_id:
        try:
            user_uuid = UUID(user_init.anonymous_user_id)
            existing_user = db.query(User).filter(User.id == user_uuid).first()
            
            if existing_user:
                return UserResponse(
                    user_id=existing_user.id,
                    status=existing_user.status
                )
        except ValueError:
            # 无效的 UUID，创建新用户
            pass
    
    # 创建新用户
    new_user = User(
        id=uuid.uuid4(),
        status="ONBOARDING"
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return UserResponse(
        user_id=new_user.id,
        status=new_user.status
    )

