"""聊天相关API端点"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from uuid import UUID
from typing import List
import logging

from app.core.database import get_db
from app.core.config import settings
from app.models.chat import ChatMessage
from app.models.profile import CurrentProfile, FutureProfile
from app.models.letter import LetterReply
from app.schemas.chat import (
    ChatMessageSend,
    ChatMessageResponse
)
from app.services.ai_service import ai_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/{future_profile_id}/history", response_model=List[ChatMessageResponse])
async def get_chat_history(
    future_profile_id: UUID,
    user_id: str,
    db: Session = Depends(get_db)
):
    """
    F3.2.3: 获取聊天历史
    
    - 返回与指定未来人设的所有聊天记录
    - 按时间排序
    """
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user_id")
    
    # 查询聊天消息
    messages = db.query(ChatMessage).filter(
        ChatMessage.user_id == user_uuid,
        ChatMessage.future_profile_id == future_profile_id
    ).order_by(ChatMessage.created_at).all()
    
    return [
        ChatMessageResponse(
            message_id=msg.id,
            sender=msg.sender,
            content=msg.content,
            created_at=msg.created_at
        )
        for msg in messages
    ]


@router.post("/{future_profile_id}/send", response_model=ChatMessageResponse, status_code=201)
async def send_chat_message(
    future_profile_id: UUID,
    message: ChatMessageSend,
    db: Session = Depends(get_db)
):
    """
    F3.2.2: 发送聊天消息 (同步 + 5条限制)
    
    - 检查消息数量限制 (5条)
    - 同步调用 AI 服务生成回复
    - 存储用户消息和AI回复
    - 如果是第5条，更新 chat_status = 'COMPLETED'
    """
    try:
        # 1. 检查消息数量
        user_message_count = db.query(func.count(ChatMessage.id)).filter(
            ChatMessage.user_id == message.user_id,
            ChatMessage.future_profile_id == future_profile_id,
            ChatMessage.sender == 'USER'
        ).scalar()
        
        if user_message_count >= settings.MAX_CHAT_MESSAGES:
            raise HTTPException(
                status_code=403,
                detail={
                    "code": "MESSAGE_LIMIT_EXCEEDED",
                    "message": f"您已达到{settings.MAX_CHAT_MESSAGES}条消息的限制",
                    "max_messages": settings.MAX_CHAT_MESSAGES,
                    "current_count": user_message_count
                }
            )
        
        # 2. 存储用户消息
        user_msg = ChatMessage(
            user_id=message.user_id,
            future_profile_id=future_profile_id,
            sender='USER',
            content=message.content
        )
        db.add(user_msg)
        db.commit()
        
        # 3. 加载上下文数据
        # 3.1 未来人设
        future_profile = db.query(FutureProfile).filter(
            FutureProfile.id == future_profile_id
        ).first()
        
        if not future_profile:
            raise HTTPException(status_code=404, detail="Future profile not found")
        
        # 3.2 当前档案 (v1.3 精简版，不含story_data)
        current_profile = db.query(CurrentProfile).filter(
            CurrentProfile.user_id == message.user_id
        ).first()
        
        if not current_profile:
            raise HTTPException(status_code=404, detail="Current profile not found")
        
        # v1.3: 构建精简版数据（不含 story_data）
        current_profile_lite = {
            "demo_data": current_profile.demo_data,
            "vals_data": current_profile.vals_data,
            "bfi_data": current_profile.bfi_data
            # 注意: 不含 story_data，以减少延迟
        }
        
        # 3.3 最近聊天历史 (最多10条)
        recent_messages = db.query(ChatMessage).filter(
            ChatMessage.user_id == message.user_id,
            ChatMessage.future_profile_id == future_profile_id
        ).order_by(ChatMessage.created_at.desc()).limit(10).all()
        
        recent_messages.reverse()  # 时间正序
        chat_history = "\n".join([
            f"[{msg.sender}]: {msg.content}"
            for msg in recent_messages
        ])
        
        # 4. 调用 AI 服务生成回复 (v1.3)
        ai_response = ai_service.generate_chat_response(
            db=db,
            user_id=message.user_id,
            future_profile_id=future_profile_id,
            future_profile_name=future_profile.profile_name,
            future_profile_description=future_profile.profile_description,
            current_profile_data_lite=current_profile_lite,
            user_new_message=message.content,
            recent_chat_history=chat_history
        )
        
        # 5. 存储 AI 回复
        ai_msg = ChatMessage(
            user_id=message.user_id,
            future_profile_id=future_profile_id,
            sender='AI',
            content=ai_response
        )
        db.add(ai_msg)
        
        # 6. 检查是否是第5条消息
        is_fifth_message = (user_message_count + 1) >= settings.MAX_CHAT_MESSAGES
        
        if is_fifth_message:
            # 更新 letter_reply 的 chat_status
            letter_reply = db.query(LetterReply).filter(
                LetterReply.future_profile_id == future_profile_id,
                LetterReply.chat_status == 'NOT_STARTED'
            ).first()
            
            if letter_reply:
                letter_reply.chat_status = 'COMPLETED'
                logger.info(f"Chat completed for reply {letter_reply.id}")
        
        db.commit()
        db.refresh(ai_msg)
        
        logger.info(f"Chat message processed for user {message.user_id}")
        
        return ChatMessageResponse(
            message_id=ai_msg.id,
            sender=ai_msg.sender,
            content=ai_msg.content,
            created_at=ai_msg.created_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to send chat message: {e}")
        raise HTTPException(status_code=500, detail="Failed to send message")

