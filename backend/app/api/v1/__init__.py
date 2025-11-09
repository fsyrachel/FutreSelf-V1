"""API v1 路由"""

from fastapi import APIRouter

from app.api.v1.endpoints import user, profile, letter, chat, report

api_router = APIRouter()

# 包含各模块路由
api_router.include_router(user.router, prefix="/user", tags=["用户"])
api_router.include_router(profile.router, prefix="/profile", tags=["档案"])
api_router.include_router(letter.router, prefix="/letters", tags=["信件"])
api_router.include_router(letter.inbox_router, prefix="/inbox", tags=["收信箱"])
api_router.include_router(chat.router, prefix="/chat", tags=["聊天"])
api_router.include_router(report.router, prefix="/report", tags=["报告"])

