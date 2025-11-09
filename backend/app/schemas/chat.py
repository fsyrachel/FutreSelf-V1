"""聊天相关Schema - 占位文件"""

from pydantic import BaseModel
from typing import List
from uuid import UUID
from datetime import datetime


class ChatMessageSend(BaseModel):
    """发送聊天消息"""
    user_id: UUID
    content: str


class ChatMessageResponse(BaseModel):
    """聊天消息响应"""
    message_id: UUID
    sender: str  # USER | AI
    content: str
    created_at: datetime


class ChatHistoryResponse(BaseModel):
    """聊天历史响应"""
    messages: List[ChatMessageResponse]

