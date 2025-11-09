"""报告相关API端点"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from uuid import UUID
import json
import logging

from app.core.database import get_db
from app.models.report import Report
from app.schemas.report import (
    ReportGenerate,
    ReportStatusResponse,
    ReportResponse
)
from app.worker.tasks import generate_report_task

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/generate", status_code=202)
async def trigger_report_generation(
    report_gen: ReportGenerate,
    db: Session = Depends(get_db)
):
    """
    F5.1: 触发报告生成 (异步)
    
    - 创建报告记录 (status=GENERATING)
    - 推送异步任务到 Worker
    - 返回 202 Accepted
    """
    try:
        # 检查是否已有进行中的报告
        existing_report = db.query(Report).filter(
            Report.user_id == report_gen.user_id,
            Report.status == 'GENERATING'
        ).first()
        
        if existing_report:
            return {
                "report_id": str(existing_report.id),
                "status": "GENERATING",
                "message": "Report generation already in progress"
            }
        
        # 推送异步任务
        task = generate_report_task.delay(str(report_gen.user_id))
        
        logger.info(f"Report generation triggered for user {report_gen.user_id}")
        
        return {
            "status": "GENERATING",
            "message": "Report generation started"
        }
        
    except Exception as e:
        logger.error(f"Failed to trigger report generation: {e}")
        raise HTTPException(status_code=500, detail="Failed to start report generation")


@router.get("/status", response_model=ReportStatusResponse)
async def get_report_status(
    user_id: str = Query(..., description="用户UUID"),
    db: Session = Depends(get_db)
):
    """
    F5.3: 检查报告状态 (轮询)
    
    - 查询最新报告的状态
    - 返回 GENERATING 或 READY
    """
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user_id")
    
    # 查询最新报告
    report = db.query(Report).filter(
        Report.user_id == user_uuid
    ).order_by(Report.created_at.desc()).first()
    
    if not report:
        raise HTTPException(status_code=404, detail="No report found")
    
    return ReportStatusResponse(status=report.status)


@router.get("/latest", response_model=ReportResponse)
async def get_latest_report(
    user_id: str = Query(..., description="用户UUID"),
    db: Session = Depends(get_db)
):
    """
    F5.2: 获取最新报告
    
    - 返回 WOOP 框架的报告内容
    - 只返回状态为 READY 的报告
    """
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user_id")
    
    # 查询最新的 READY 报告
    report = db.query(Report).filter(
        Report.user_id == user_uuid,
        Report.status == 'READY'
    ).order_by(Report.created_at.desc()).first()
    
    if not report:
        raise HTTPException(status_code=404, detail="No ready report found")
    
    # 解析 JSON 内容
    try:
        content_dict = json.loads(report.content)
    except json.JSONDecodeError:
        logger.error(f"Failed to parse report content for report {report.id}")
        content_dict = {
            "W": "报告生成出错",
            "O": "报告生成出错",
            "O": "报告生成出错",
            "P": "报告生成出错"
        }
    
    return ReportResponse(
        report_id=report.id,
        status=report.status,
        content=content_dict
    )

