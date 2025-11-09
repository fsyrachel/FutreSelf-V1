"""聊天模型"""

from sqlalchemy import Column, String, Text, ForeignKey, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid

from app.core.database import Base


class ChatMessage(Base):
    """聊天消息表 - 表6"""
    
    __tablename__ = "chat_messages"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    future_profile_id = Column(UUID(as_uuid=True), ForeignKey("future_profiles.id", ondelete="CASCADE"), nullable=False)
    sender = Column(String(50), nullable=False)  # USER | AI
    content = Column(Text, nullable=False)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<ChatMessage(id={self.id}, sender={self.sender})>"

