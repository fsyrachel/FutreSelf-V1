"""应用配置管理"""

from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """应用设置"""
    
    # 基础配置
    APP_NAME: str = "FutureSelf"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"
    DEBUG: bool = True
    
    # 数据库
    DATABASE_URL: str
    
    # Redis
    REDIS_URL: str
    
    # OpenAI
    OPENAI_API_KEY: str
    OPENAI_MODEL_CHAT: str = "gpt-4o-mini"
    OPENAI_MODEL_EMBEDDING: str = "text-embedding-3-small"
    
    # Anthropic
    ANTHROPIC_API_KEY: str
    ANTHROPIC_MODEL_FAST: str = "claude-3-haiku-20240307"
    ANTHROPIC_MODEL_POWERFUL: str = "claude-3-sonnet-20240229"
    
    # LangSmith
    LANGCHAIN_TRACING_V2: bool = False
    LANGCHAIN_API_KEY: str = ""
    LANGCHAIN_PROJECT: str = "future-self-v1"
    
    # 数据加密 (v1.3)
    ENCRYPTION_KEY: str = ""  # Fernet加密密钥，生产环境必须设置
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]
    
    # Celery
    CELERY_BROKER_URL: str
    CELERY_RESULT_BACKEND: str
    
    # AI 配置
    MAX_CHAT_MESSAGES: int = 5
    RAG_TOP_K: int = 5
    CHAT_TIMEOUT_SECONDS: int = 8
    LETTER_REPLY_TIMEOUT_SECONDS: int = 300
    REPORT_GENERATION_TIMEOUT_SECONDS: int = 180
    
    # 数据验证
    MIN_LETTER_LENGTH: int = 100
    MAX_LETTER_LENGTH: int = 5000
    MIN_PROFILE_DESC_LENGTH: int = 100
    MAX_PROFILE_DESC_LENGTH: int = 2000
    MAX_FUTURE_PROFILES: int = 3
    
    # 日志
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

