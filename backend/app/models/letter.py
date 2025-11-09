"""信件模型"""

from sqlalchemy import Column, String, Text, ForeignKey, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid

from app.core.database import Base


class Letter(Base):
    """信件表 - 表4"""
    
    __tablename__ = "letters"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    content = Column(Text, nullable=False)
    status = Column(String(50), nullable=False, default="PENDING")  # PENDING | REPLIES_READY
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<Letter(id={self.id}, status={self.status})>"


class LetterReply(Base):
    """回信表 - 表5"""
    
    __tablename__ = "letter_replies"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    letter_id = Column(UUID(as_uuid=True), ForeignKey("letters.id", ondelete="CASCADE"), nullable=False)
    future_profile_id = Column(UUID(as_uuid=True), ForeignKey("future_profiles.id", ondelete="CASCADE"), nullable=False)
    content = Column(Text, nullable=False)
    chat_status = Column(String(50), nullable=False, default="NOT_STARTED")  # NOT_STARTED | COMPLETED
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<LetterReply(id={self.id}, chat_status={self.chat_status})>"

