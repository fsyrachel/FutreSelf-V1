"""向量记忆模型"""

from sqlalchemy import Column, String, Text, ForeignKey, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector
import uuid

from app.core.database import Base


class VectorMemory(Base):
    """向量记忆表 - 表8 (pgvector)"""
    
    __tablename__ = "vector_memory"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    future_profile_id = Column(UUID(as_uuid=True), ForeignKey("future_profiles.id", ondelete="CASCADE"), nullable=True)  # NULL 表示共享记忆
    doc_type = Column(String(50), nullable=False)  # future_profile | letter
    source_doc_id = Column(UUID(as_uuid=True), nullable=False)  # 来源文档的 ID
    text_chunk = Column(Text, nullable=False)  # 文本块原文
    embedding = Column(Vector(1536), nullable=False)  # OpenAI text-embedding-3-small 向量
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<VectorMemory(id={self.id}, doc_type={self.doc_type})>"

