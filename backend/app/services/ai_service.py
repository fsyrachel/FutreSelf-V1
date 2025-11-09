"""AI 服务 - LangChain 集成"""

from typing import Dict, Any, Optional
from uuid import UUID
from sqlalchemy.orm import Session
import logging
import json

from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain.schema import HumanMessage, SystemMessage

from app.core.config import settings
from app.services.prompt_templates import PromptTemplates
from app.services.vector_service import vector_service

logger = logging.getLogger(__name__)


class AIService:
    """AI 服务 - 封装所有 LLM 调用"""
    
    def __init__(self):
        # 强模型 (用于回信和报告生成)
        self.powerful_llm = ChatOpenAI(
            model=settings.OPENAI_MODEL_CHAT,
            temperature=0.7,
            api_key=settings.OPENAI_API_KEY
        )
        
        # 快速模型 (用于聊天和验证)
        self.fast_llm = ChatAnthropic(
            model=settings.ANTHROPIC_MODEL_FAST,
            temperature=0.7,
            api_key=settings.ANTHROPIC_API_KEY
        )
    
    def generate_letter_reply(
        self,
        db: Session,
        user_id: UUID,
        future_profile_name: str,
        future_profile_description: str,
        current_profile_data: Dict[str, Any],
        user_letter_content: str
    ) -> str:
        """
        F4.3: 生成回信 (LetterReplyChain)
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            future_profile_name: 未来人设名称
            future_profile_description: 未来人设描述
            current_profile_data: 完整的当前档案数据
            user_letter_content: 用户信件内容
            
        Returns:
            AI 生成的回信
        """
        try:
            # 构建 Prompt
            prompt = PromptTemplates.letter_reply_prompt(
                future_profile_name=future_profile_name,
                future_profile_description=future_profile_description,
                current_profile_data=json.dumps(current_profile_data, ensure_ascii=False, indent=2),
                user_letter_content=user_letter_content
            )
            
            # 调用 LLM
            messages = [HumanMessage(content=prompt)]
            response = self.powerful_llm.invoke(messages)
            reply_content = response.content
            
            # F4.6: 一致性监督
            if not self.validate_response(future_profile_description, reply_content):
                logger.warning("Letter reply failed validation, retrying...")
                # 重试一次
                response = self.powerful_llm.invoke(messages)
                reply_content = response.content
            
            logger.info(f"Generated letter reply for user {user_id}")
            return reply_content
            
        except Exception as e:
            logger.error(f"Failed to generate letter reply: {e}")
            # 返回降级响应
            return f"亲爱的过去的我，\n\n感谢你的来信。作为{future_profile_name}，我很高兴能与你对话。让我们在聊天中继续深入探讨吧。\n\n来自未来的你"
    
    def generate_chat_response(
        self,
        db: Session,
        user_id: UUID,
        future_profile_id: UUID,
        future_profile_name: str,
        future_profile_description: str,
        current_profile_data_lite: Dict[str, Any],
        user_new_message: str,
        recent_chat_history: str
    ) -> str:
        """
        F4.4: 生成聊天响应 (ChatResponseChain)
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            future_profile_id: 未来档案ID
            future_profile_name: 未来人设名称
            future_profile_description: 未来人设描述
            current_profile_data_lite: 精简版档案数据 (不含story_data)
            user_new_message: 用户新消息
            recent_chat_history: 最近聊天历史
            
        Returns:
            AI 生成的回复
        """
        try:
            # F4.2: RAG 检索
            rag_chunks = vector_service.retrieve_relevant_chunks(
                db=db,
                user_id=user_id,
                query_text=user_new_message,
                future_profile_id=future_profile_id,
                top_k=settings.RAG_TOP_K
            )
            rag_memory = "\n\n".join(rag_chunks) if rag_chunks else "暂无相关记忆"
            
            # 构建 Prompt
            prompt = PromptTemplates.chat_response_prompt(
                future_profile_name=future_profile_name,
                future_profile_description=future_profile_description,
                current_profile_data_lite=json.dumps(current_profile_data_lite, ensure_ascii=False, indent=2),
                rag_memory_chunks=rag_memory,
                recent_chat_history=recent_chat_history,
                user_new_message=user_new_message
            )
            
            # 调用快速 LLM (Haiku)
            messages = [HumanMessage(content=prompt)]
            response = self.fast_llm.invoke(messages)
            chat_response = response.content
            
            logger.info(f"Generated chat response for user {user_id}")
            return chat_response
            
        except Exception as e:
            logger.error(f"Failed to generate chat response: {e}")
            return "抱歉，我现在有些困惑，能否换个方式问我？"
    
    def validate_response(
        self,
        future_profile_description: str,
        ai_draft_response: str
    ) -> bool:
        """
        F4.6: AI 一致性监督 (Validator_Chain)
        
        Args:
            future_profile_description: 未来人设描述
            ai_draft_response: AI 生成的回复
            
        Returns:
            是否通过验证 (True/False)
        """
        try:
            # 构建验证 Prompt
            prompt = PromptTemplates.validator_prompt(
                future_profile_description=future_profile_description,
                ai_draft_response=ai_draft_response
            )
            
            # 调用快速 LLM
            messages = [HumanMessage(content=prompt)]
            response = self.fast_llm.invoke(messages)
            result = response.content.strip().upper()
            
            is_valid = result == "Y"
            
            if not is_valid:
                logger.warning(f"Response failed validation: {result}")
            
            return is_valid
            
        except Exception as e:
            logger.error(f"Validation failed: {e}")
            return True  # 验证失败时默认通过，避免阻塞
    
    def generate_report(
        self,
        db: Session,
        user_id: UUID,
        current_profile_data: Dict[str, Any],
        user_letter_content: str,
        full_chat_history: str
    ) -> Dict[str, str]:
        """
        F4.5: 生成总结报告 (MetaAgent_Chain)
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            current_profile_data: 完整档案数据
            user_letter_content: 原始信件
            full_chat_history: 完整聊天记录
            
        Returns:
            WOOP 报告 (Dict)
        """
        try:
            # 构建 Prompt
            prompt = PromptTemplates.report_generation_prompt(
                current_profile_data=json.dumps(current_profile_data, ensure_ascii=False, indent=2),
                user_letter_content=user_letter_content,
                full_chat_history=full_chat_history
            )
            
            # 调用 LLM
            messages = [HumanMessage(content=prompt)]
            response = self.powerful_llm.invoke(messages)
            
            # 解析 JSON 响应
            try:
                report_data = json.loads(response.content)
            except json.JSONDecodeError:
                logger.error("Failed to parse report JSON, using fallback")
                report_data = {
                    "W": "探索职业发展的可能性",
                    "O": "找到适合自己的职业道路",
                    "O": "不确定性和转型的挑战",
                    "P": "继续探索和尝试不同的方向"
                }
            
            logger.info(f"Generated report for user {user_id}")
            return report_data
            
        except Exception as e:
            logger.error(f"Failed to generate report: {e}")
            return {
                "W": "职业探索",
                "O": "找到方向",
                "O": "面临挑战",
                "P": "继续努力"
            }


# 全局实例
ai_service = AIService()

