"""报告相关Schema - 占位文件"""

from pydantic import BaseModel
from typing import Dict
from uuid import UUID


class ReportGenerate(BaseModel):
    """触发报告生成"""
    user_id: UUID


class ReportStatusResponse(BaseModel):
    """报告状态响应"""
    status: str  # GENERATING | READY


class ReportResponse(BaseModel):
    """报告响应"""
    report_id: UUID
    status: str
    content: Dict[str, str]  # WOOP structure

