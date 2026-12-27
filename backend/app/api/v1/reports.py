import uuid
from datetime import date, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.repositories.report_repository import ReportRepository
from app.agents.orchestrator import skinmatch_orchestrator
from app.schemas.report import ProgressReportResponse

router = APIRouter(prefix="/reports", tags=["Progress Reports"])


@router.get("/weekly", response_model=ProgressReportResponse)
async def get_or_generate_weekly_report(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    initial_state = {
        "request_id": str(uuid.uuid4()),
        "user_id": str(current_user.id),
        "request_type": "weekly_report",
        "errors": [],
        "completed_steps": []
    }

    final_state = await skinmatch_orchestrator.ainvoke(
        initial_state,
        config={"configurable": {"db": db}}
    )

    report_payload = final_state.get("report_result") or {}
    today = date.today()
    period_start = today - timedelta(days=7)

    repo = ReportRepository(db)
    saved = await repo.save_report(
        user_id=current_user.id,
        report_type="weekly",
        period_start=period_start,
        period_end=today,
        report_json=report_payload
    )

    return saved


@router.get("/monthly", response_model=ProgressReportResponse)
async def get_or_generate_monthly_report(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    initial_state = {
        "request_id": str(uuid.uuid4()),
        "user_id": str(current_user.id),
        "request_type": "monthly_report",
        "errors": [],
        "completed_steps": []
    }

    final_state = await skinmatch_orchestrator.ainvoke(
        initial_state,
        config={"configurable": {"db": db}}
    )

    report_payload = final_state.get("report_result") or {}
    today = date.today()
    period_start = today - timedelta(days=30)

    repo = ReportRepository(db)
    saved = await repo.save_report(
        user_id=current_user.id,
        report_type="monthly",
        period_start=period_start,
        period_end=today,
        report_json=report_payload
    )

    return saved

