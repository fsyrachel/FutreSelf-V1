"""Celery 异步任务定义"""

from uuid import UUID
import logging
import json

from app.worker import celery_app
from app.core.database import SessionLocal
from app.models.letter import Letter, LetterReply
from app.models.profile import CurrentProfile, FutureProfile
from app.models.chat import ChatMessage
from app.models.report import Report
from app.services.ai_service import ai_service
from app.services.vector_service import vector_service

logger = logging.getLogger(__name__)


@celery_app.task(name="process_letter", bind=True)
def process_letter(self, letter_id: str):
    """
    F4.3: 异步处理信件，生成所有未来人设的回信
    
    Args:
        letter_id: 信件UUID (字符串格式)
    """
    db = SessionLocal()
    
    try:
        letter_uuid = UUID(letter_id)
        logger.info(f"Processing letter {letter_id}")
        
        # 1. 加载信件
        letter = db.query(Letter).filter(Letter.id == letter_uuid).first()
        if not letter:
            raise ValueError(f"Letter {letter_id} not found")
        
        # 2. 向量化信件内容
        vector_service.store_vector(
            db=db,
            user_id=letter.user_id,
            text=letter.content,
            doc_type='letter',
            source_doc_id=letter.id,
            future_profile_id=None  # 信件是共享记忆
        )
        
        # 3. 加载用户的当前档案 (v1.3)
        current_profile = db.query(CurrentProfile).filter(
            CurrentProfile.user_id == letter.user_id
        ).first()
        
        if not current_profile:
            raise ValueError(f"Current profile not found for user {letter.user_id}")
        
        # v1.3: 构建完整档案数据（包含所有4个字段）
        current_profile_data = {
            "demo_data": current_profile.demo_data,
            "vals_data": current_profile.vals_data,
            "bfi_data": current_profile.bfi_data,
            "story_data": current_profile.story_data  # F4.3 加载完整数据
        }
        
        # 4. 加载所有未来档案
        future_profiles = db.query(FutureProfile).filter(
            FutureProfile.user_id == letter.user_id
        ).all()
        
        if not future_profiles:
            raise ValueError(f"No future profiles found for user {letter.user_id}")
        
        # 5. 为每个未来人设生成回信
        for profile in future_profiles:
            logger.info(f"Generating reply from {profile.profile_name}")
            
            # 调用 AI 服务生成回信
            reply_content = ai_service.generate_letter_reply(
                db=db,
                user_id=letter.user_id,
                future_profile_name=profile.profile_name,
                future_profile_description=profile.profile_description,
                current_profile_data=current_profile_data,
                user_letter_content=letter.content
            )
            
            # 存储回信
            letter_reply = LetterReply(
                letter_id=letter.id,
                future_profile_id=profile.id,
                content=reply_content,
                chat_status='NOT_STARTED'  # v1.2 新增字段
            )
            db.add(letter_reply)
        
        # 6. 更新信件状态
        letter.status = 'REPLIES_READY'
        db.commit()
        
        logger.info(f"Successfully processed letter {letter_id}")
        return {"status": "success", "letter_id": letter_id}
        
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to process letter {letter_id}: {e}")
        
        # 更新状态为失败
        try:
            letter = db.query(Letter).filter(Letter.id == UUID(letter_id)).first()
            if letter:
                letter.status = 'FAILED'
                db.commit()
        except:
            pass
        
        raise
        
    finally:
        db.close()


@celery_app.task(name="generate_report", bind=True)
def generate_report_task(self, user_id: str):
    """
    F4.5: 异步生成用户的职业洞见报告 (WOOP)
    
    Args:
        user_id: 用户UUID (字符串格式)
    """
    db = SessionLocal()
    
    try:
        user_uuid = UUID(user_id)
        logger.info(f"Generating report for user {user_id}")
        
        # 1. 创建报告记录 (状态: GENERATING)
        report = Report(
            user_id=user_uuid,
            content="",  # 暂时为空
            status='GENERATING'
        )
        db.add(report)
        db.commit()
        db.refresh(report)
        
        # 2. 加载当前档案 (v1.3)
        current_profile = db.query(CurrentProfile).filter(
            CurrentProfile.user_id == user_uuid
        ).first()
        
        if not current_profile:
            raise ValueError(f"Current profile not found for user {user_id}")
        
        # v1.3: 构建完整档案数据
        current_profile_data = {
            "demo_data": current_profile.demo_data,
            "vals_data": current_profile.vals_data,
            "bfi_data": current_profile.bfi_data,
            "story_data": current_profile.story_data
        }
        
        # 3. 加载原始信件
        letter = db.query(Letter).filter(
            Letter.user_id == user_uuid
        ).order_by(Letter.created_at.desc()).first()
        
        if not letter:
            raise ValueError(f"No letter found for user {user_id}")
        
        # 4. 加载所有聊天记录
        chat_messages = db.query(ChatMessage).filter(
            ChatMessage.user_id == user_uuid
        ).order_by(ChatMessage.created_at).all()
        
        # 格式化聊天历史
        chat_history = "\n\n".join([
            f"[{msg.sender}]: {msg.content}"
            for msg in chat_messages
        ])
        
        # 5. 调用 AI 服务生成报告
        report_data = ai_service.generate_report(
            db=db,
            user_id=user_uuid,
            current_profile_data=current_profile_data,
            user_letter_content=letter.content,
            full_chat_history=chat_history
        )
        
        # 6. 更新报告
        report.content = json.dumps(report_data, ensure_ascii=False)
        report.status = 'READY'
        db.commit()
        
        logger.info(f"Successfully generated report for user {user_id}")
        return {"status": "success", "report_id": str(report.id)}
        
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to generate report for user {user_id}: {e}")
        
        # 更新状态为失败
        try:
            report = db.query(Report).filter(
                Report.user_id == UUID(user_id),
                Report.status == 'GENERATING'
            ).first()
            if report:
                report.status = 'FAILED'
                db.commit()
        except:
            pass
        
        raise
        
    finally:
        db.close()

