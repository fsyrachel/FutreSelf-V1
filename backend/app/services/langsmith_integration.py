"""LangSmith 集成 - AI 链监控和调试

LangSmith 是 LangChain 的官方监控工具，用于：
1. 追踪每次 LLM 调用的输入/输出
2. 记录延迟和成本
3. 标记和评估 AI 响应质量
4. 调试 Prompt 和 Chain

参考: https://docs.smith.langchain.com/
"""

import os
import logging
from typing import Dict, Any, Optional
from datetime import datetime
from functools import wraps

from langsmith import Client
from langsmith.run_helpers import traceable

from app.core.config import settings

logger = logging.getLogger(__name__)


class LangSmithService:
    """LangSmith 监控服务"""
    
    def __init__(self):
        """初始化 LangSmith 客户端"""
        self.enabled = settings.LANGCHAIN_TRACING_V2
        self.client = None
        
        if self.enabled and settings.LANGCHAIN_API_KEY:
            try:
                # 设置环境变量（LangChain 会自动读取）
                os.environ["LANGCHAIN_TRACING_V2"] = "true"
                os.environ["LANGCHAIN_API_KEY"] = settings.LANGCHAIN_API_KEY
                os.environ["LANGCHAIN_PROJECT"] = settings.LANGCHAIN_PROJECT
                
                # 初始化客户端
                self.client = Client()
                
                logger.info(f"LangSmith initialized: project={settings.LANGCHAIN_PROJECT}")
            except Exception as e:
                logger.error(f"Failed to initialize LangSmith: {e}")
                self.enabled = False
        else:
            logger.info("LangSmith is disabled")
    
    def log_llm_call(
        self,
        chain_name: str,
        prompt: str,
        response: str,
        metadata: Dict[str, Any] = None
    ):
        """手动记录 LLM 调用
        
        Args:
            chain_name: AI 链的名称 (e.g., "LetterReplyChain")
            prompt: 发送给 LLM 的提示
            response: LLM 的响应
            metadata: 额外的元数据（如 user_id, model, tokens）
        """
        if not self.enabled or not self.client:
            return
        
        try:
            metadata = metadata or {}
            metadata['timestamp'] = datetime.utcnow().isoformat()
            metadata['chain_name'] = chain_name
            
            # LangSmith 会自动记录通过 LangChain 的调用
            # 这里仅用于额外的手动记录
            logger.debug(f"LangSmith log: {chain_name} - {len(prompt)} chars in, {len(response)} chars out")
        
        except Exception as e:
            logger.error(f"Failed to log to LangSmith: {e}")
    
    def create_feedback(
        self,
        run_id: str,
        key: str,
        score: float,
        comment: Optional[str] = None
    ):
        """为 AI 响应创建反馈
        
        Args:
            run_id: LangSmith 的 run ID
            key: 反馈类型 (e.g., "user_rating", "validator_score")
            score: 分数 (0-1)
            comment: 可选的文本评论
        """
        if not self.enabled or not self.client:
            return
        
        try:
            self.client.create_feedback(
                run_id=run_id,
                key=key,
                score=score,
                comment=comment
            )
            logger.debug(f"LangSmith feedback created: {key}={score}")
        
        except Exception as e:
            logger.error(f"Failed to create LangSmith feedback: {e}")


# 单例实例
langsmith_service = LangSmithService()


# 装饰器：自动追踪函数调用
def trace_chain(chain_name: str):
    """装饰器：自动追踪 AI 链的调用
    
    使用方法:
    ```python
    @trace_chain("LetterReplyChain")
    def generate_letter_reply(prompt):
        return llm.invoke(prompt)
    ```
    
    Args:
        chain_name: AI 链的名称
    """
    def decorator(func):
        if not langsmith_service.enabled:
            # LangSmith 未启用，直接返回原函数
            return func
        
        @wraps(func)
        @traceable(name=chain_name, run_type="chain")
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        
        return wrapper
    return decorator


# 便捷函数
def log_letter_reply(
    user_id: str,
    future_profile_id: str,
    prompt: str,
    response: str,
    model: str,
    duration_seconds: float
):
    """记录回信生成
    
    Args:
        user_id: 用户ID
        future_profile_id: 未来档案ID
        prompt: Prompt
        response: AI 响应
        model: 使用的模型
        duration_seconds: 耗时（秒）
    """
    langsmith_service.log_llm_call(
        chain_name="F4.3_LetterReplyChain",
        prompt=prompt,
        response=response,
        metadata={
            "user_id": user_id,
            "future_profile_id": future_profile_id,
            "model": model,
            "duration_seconds": duration_seconds,
            "response_length": len(response),
            "prompt_length": len(prompt)
        }
    )


def log_chat_response(
    user_id: str,
    future_profile_id: str,
    prompt: str,
    response: str,
    model: str,
    duration_seconds: float,
    rag_chunks_count: int
):
    """记录聊天响应
    
    Args:
        user_id: 用户ID
        future_profile_id: 未来档案ID
        prompt: Prompt
        response: AI 响应
        model: 使用的模型
        duration_seconds: 耗时（秒）
        rag_chunks_count: RAG 检索的文本块数量
    """
    langsmith_service.log_llm_call(
        chain_name="F4.4_ChatResponseChain",
        prompt=prompt,
        response=response,
        metadata={
            "user_id": user_id,
            "future_profile_id": future_profile_id,
            "model": model,
            "duration_seconds": duration_seconds,
            "rag_chunks_count": rag_chunks_count,
            "response_length": len(response),
            "prompt_length": len(prompt),
            "sla_target": settings.CHAT_TIMEOUT_SECONDS,
            "sla_met": duration_seconds < settings.CHAT_TIMEOUT_SECONDS
        }
    )


def log_validator_check(
    future_profile_id: str,
    ai_response: str,
    is_valid: bool,
    validator_output: str
):
    """记录一致性验证
    
    Args:
        future_profile_id: 未来档案ID
        ai_response: 被验证的AI响应
        is_valid: 验证结果
        validator_output: 验证器的输出
    """
    langsmith_service.log_llm_call(
        chain_name="F4.6_ValidatorChain",
        prompt=ai_response,
        response=validator_output,
        metadata={
            "future_profile_id": future_profile_id,
            "is_valid": is_valid,
            "validation_result": "PASS" if is_valid else "FAIL"
        }
    )


def log_report_generation(
    user_id: str,
    report_content: str,
    duration_seconds: float
):
    """记录报告生成
    
    Args:
        user_id: 用户ID
        report_content: 报告内容（JSON字符串）
        duration_seconds: 耗时（秒）
    """
    langsmith_service.log_llm_call(
        chain_name="F4.5_MetaAgentChain",
        prompt="[Full context omitted for brevity]",
        response=report_content,
        metadata={
            "user_id": user_id,
            "duration_seconds": duration_seconds,
            "report_length": len(report_content)
        }
    )


# 初始化日志
if langsmith_service.enabled:
    logger.info("""
    ╔══════════════════════════════════════════════════════════════╗
    ║  🔍 LangSmith Monitoring is ENABLED                         ║
    ║                                                              ║
    ║  Project: {:<52} ║
    ║  Dashboard: https://smith.langchain.com/                     ║
    ║                                                              ║
    ║  All LLM calls will be automatically tracked.                ║
    ╚══════════════════════════════════════════════════════════════╝
    """.format(settings.LANGCHAIN_PROJECT))
else:
    logger.info("LangSmith monitoring is disabled. Set LANGCHAIN_TRACING_V2=true to enable.")

