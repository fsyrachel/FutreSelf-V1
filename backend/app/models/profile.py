"""档案模型 - DB v1.3"""

from sqlalchemy import Column, String, Text, ForeignKey, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid

from app.core.database import Base


class CurrentProfile(Base):
    """当前档案表 - 表2 (v1.3 重构)"""
    
    __tablename__ = "current_profiles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)
    
    # v1.3: 4个独立的JSONB字段
    demo_data = Column(JSONB, nullable=False)   # 基本信息
    vals_data = Column(JSONB, nullable=False)   # 价值观 (PVQ-10)
    bfi_data = Column(JSONB, nullable=False)    # 人格特质 (BFI-10)
    story_data = Column(JSONB, nullable=False)  # 生命故事 (3个开放问题)
    
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    
    def __repr__(self):
        return f"<CurrentProfile(id={self.id}, user_id={self.user_id})>"


class FutureProfile(Base):
    """未来档案表 - 表3 (v1.3 重构)"""
    
    __tablename__ = "future_profiles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    profile_name = Column(Text, nullable=False)  # 人设名称
    
    # v1.3: 3个原始字段 (来自F2.2问卷)
    future_values = Column(Text, nullable=False)      # 价值观
    future_vision = Column(Text, nullable=False)      # 愿景
    future_obstacles = Column(Text, nullable=False)   # 障碍
    
    # v1.3: V1核心妥协 - 由API同步拼接生成
    profile_description = Column(Text, nullable=False)  # AI读取的人设描述
    
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    
    def __repr__(self):
        return f"<FutureProfile(id={self.id}, name={self.profile_name})>"

