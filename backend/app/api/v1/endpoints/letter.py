"""信件相关API端点"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from uuid import UUID
from typing import List, Dict, Any
import logging

from app.core.database import get_db
from app.models.letter import Letter, LetterReply
from app.models.profile import FutureProfile
from app.schemas.letter import (
    LetterSubmit,
    LetterResponse,
    LetterReplyResponse,
    InboxResponse
)
from app.worker.tasks import process_letter

logger = logging.getLogger(__name__)

router = APIRouter()
inbox_router = APIRouter()


@router.post("/submit", response_model=LetterResponse, status_code=202)
async def submit_letter(
    letter: LetterSubmit,
    user_id: str = Query(..., description="用户UUID"),
    db: Session = Depends(get_db)
):
    """
    F3.1.2: 提交信件 (异步)
    
    - 立即存储信件到数据库 (status=PENDING)
    - 推送异步任务到 Worker
    - 返回 202 Accepted
    """
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user_id")
    
    try:
        # 创建信件记录
        new_letter = Letter(
            user_id=user_uuid,
            content=letter.content,
            status='PENDING'
        )
        db.add(new_letter)
        db.commit()
        db.refresh(new_letter)
        
        # 推送异步任务
        process_letter.delay(str(new_letter.id))
        
        logger.info(f"Letter {new_letter.id} submitted for user {user_id}")
        
        return LetterResponse(
            letter_id=new_letter.id,
            status='SUBMITTED'
        )
        
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to submit letter: {e}")
        raise HTTPException(status_code=500, detail="Failed to submit letter")


@router.get("/status")
async def get_letter_status(
    user_id: str = Query(..., description="用户UUID"),
    db: Session = Depends(get_db)
):
    """
    F6.6: 检查回信状态 (轮询)
    
    - 查询最新信件的状态
    - 返回 PENDING 或 REPLIES_READY
    """
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user_id")
    
    # 查询最新信件
    letter = db.query(Letter).filter(
        Letter.user_id == user_uuid
    ).order_by(Letter.created_at.desc()).first()
    
    if not letter:
        raise HTTPException(status_code=404, detail="No letter found")
    
    return {"status": letter.status}


@router.get("/reply/{reply_id}", response_model=LetterReplyResponse)
async def get_letter_reply(
    reply_id: UUID,
    db: Session = Depends(get_db)
):
    """
    F3.1.3: 获取单封回信
    
    - 返回回信完整内容
    - 包含 chat_status 状态
    """
    reply = db.query(LetterReply).filter(
        LetterReply.id == reply_id
    ).first()
    
    if not reply:
        raise HTTPException(status_code=404, detail="Reply not found")
    
    # 获取未来人设名称
    future_profile = db.query(FutureProfile).filter(
        FutureProfile.id == reply.future_profile_id
    ).first()
    
    return LetterReplyResponse(
        reply_id=reply.id,
        future_profile_id=reply.future_profile_id,
        content=reply.content,
        from_profile_name=future_profile.profile_name if future_profile else "未知",
        chat_status=reply.chat_status
    )


@inbox_router.get("/latest")
async def get_inbox(
    user_id: str = Query(..., description="用户UUID"),
    db: Session = Depends(get_db)
):
    """
    F6.5: 获取收信箱
    
    - 返回最新信件和所有回信的列表
    - 包含每个回信的 chat_status
    """
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user_id")
    
    # 查询最新信件
    letter = db.query(Letter).filter(
        Letter.user_id == user_uuid,
        Letter.status == 'REPLIES_READY'
    ).order_by(Letter.created_at.desc()).first()
    
    if not letter:
        raise HTTPException(status_code=404, detail="No ready letters found")
    
    # 查询所有回信
    replies = db.query(LetterReply).filter(
        LetterReply.letter_id == letter.id
    ).all()
    
    # 构建回信列表
    reply_list = []
    for reply in replies:
        future_profile = db.query(FutureProfile).filter(
            FutureProfile.id == reply.future_profile_id
        ).first()
        
        reply_list.append({
            "reply_id": str(reply.id),
            "future_profile_id": str(reply.future_profile_id),
            "from_profile_name": future_profile.profile_name if future_profile else "未知",
            "chat_status": reply.chat_status
        })
    
    # 信件内容摘要 (前100字)
    snippet = letter.content[:100] + "..." if len(letter.content) > 100 else letter.content
    
    return {
        "letter_id": str(letter.id),
        "letter_content_snippet": snippet,
        "replies": reply_list
    }

