"""信件相关Schema - 占位文件"""

from pydantic import BaseModel, Field
from typing import List, Optional
from uuid import UUID

from app.core.config import settings


class LetterSubmit(BaseModel):
    """提交信件"""
    content: str = Field(
        ...,
        min_length=settings.MIN_LETTER_LENGTH,
        max_length=settings.MAX_LETTER_LENGTH
    )


class LetterResponse(BaseModel):
    """信件响应"""
    letter_id: UUID
    status: str  # PENDING | REPLIES_READY


class LetterReplyResponse(BaseModel):
    """回信响应"""
    reply_id: UUID
    future_profile_id: UUID
    content: str
    from_profile_name: str
    chat_status: str  # NOT_STARTED | COMPLETED


class InboxResponse(BaseModel):
    """收信箱响应"""
    letter_id: UUID
    letter_content_snippet: str
    replies: List[dict]

