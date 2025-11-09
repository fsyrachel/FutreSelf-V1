"""向量化服务 - F4.2 RAG 记忆检索"""

from typing import List, Optional, Tuple
from uuid import UUID
from sqlalchemy.orm import Session
from openai import OpenAI
import logging

from app.core.config import settings
from app.models.vector import VectorMemory

logger = logging.getLogger(__name__)


class VectorService:
    """向量化和 RAG 检索服务"""
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL_EMBEDDING
        self.dimension = 1536  # text-embedding-3-small
    
    def create_embedding(self, text: str) -> List[float]:
        """
        创建文本向量
        
        Args:
            text: 要向量化的文本
            
        Returns:
            向量 (1536维)
        """
        try:
            response = self.client.embeddings.create(
                model=self.model,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"Failed to create embedding: {e}")
            raise
    
    def chunk_text(self, text: str, chunk_size: int = 500) -> List[str]:
        """
        将长文本分块
        
        Args:
            text: 原始文本
            chunk_size: 每块的字符数
            
        Returns:
            文本块列表
        """
        # 简单分块策略：按句子分割
        sentences = text.replace('。', '。\n').replace('！', '！\n').replace('？', '？\n').split('\n')
        sentences = [s.strip() for s in sentences if s.strip()]
        
        chunks = []
        current_chunk = ""
        
        for sentence in sentences:
            if len(current_chunk) + len(sentence) <= chunk_size:
                current_chunk += sentence
            else:
                if current_chunk:
                    chunks.append(current_chunk)
                current_chunk = sentence
        
        if current_chunk:
            chunks.append(current_chunk)
        
        return chunks if chunks else [text]
    
    def store_vector(
        self,
        db: Session,
        user_id: UUID,
        text: str,
        doc_type: str,
        source_doc_id: UUID,
        future_profile_id: Optional[UUID] = None
    ):
        """
        存储文本向量到数据库
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            text: 文本内容
            doc_type: 文档类型 (future_profile | letter)
            source_doc_id: 来源文档ID
            future_profile_id: 未来档案ID (可选)
        """
        try:
            # 分块处理
            chunks = self.chunk_text(text)
            
            for chunk in chunks:
                # 创建向量
                embedding = self.create_embedding(chunk)
                
                # 存储到数据库
                vector_memory = VectorMemory(
                    user_id=user_id,
                    future_profile_id=future_profile_id,
                    doc_type=doc_type,
                    source_doc_id=source_doc_id,
                    text_chunk=chunk,
                    embedding=embedding
                )
                db.add(vector_memory)
            
            db.commit()
            logger.info(f"Stored {len(chunks)} chunks for {doc_type} {source_doc_id}")
            
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to store vectors: {e}")
            raise
    
    def retrieve_relevant_chunks(
        self,
        db: Session,
        user_id: UUID,
        query_text: str,
        future_profile_id: Optional[UUID] = None,
        top_k: int = 5
    ) -> List[str]:
        """
        F4.2: RAG 检索相关记忆
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            query_text: 查询文本
            future_profile_id: 未来档案ID (用于过滤)
            top_k: 返回top K个相关块
            
        Returns:
            相关文本块列表
        """
        try:
            # 创建查询向量
            query_embedding = self.create_embedding(query_text)
            
            # 构建 pgvector 查询
            # 使用 <-> 操作符进行余弦距离搜索
            query = db.query(VectorMemory).filter(
                VectorMemory.user_id == user_id
            )
            
            # 多租户过滤：只检索属于该人设或共享的记忆
            if future_profile_id:
                from sqlalchemy import or_
                query = query.filter(
                    or_(
                        VectorMemory.future_profile_id == future_profile_id,
                        VectorMemory.doc_type == 'letter'  # 信件是共享记忆
                    )
                )
            
            # 按向量相似度排序
            # 注意：这里需要使用 pgvector 的操作符
            # 在实际实现中，可能需要使用原始SQL
            results = query.order_by(
                VectorMemory.embedding.cosine_distance(query_embedding)
            ).limit(top_k).all()
            
            # 提取文本块
            chunks = [result.text_chunk for result in results]
            
            logger.info(f"Retrieved {len(chunks)} chunks for query")
            return chunks
            
        except Exception as e:
            logger.error(f"Failed to retrieve chunks: {e}")
            return []  # 失败时返回空列表，不阻塞流程


# 全局实例
vector_service = VectorService()

