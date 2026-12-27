import uuid
import json
from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.repositories.tracking_repository import TrackingRepository
from app.services.image_storage_service import image_storage
from app.agents.orchestrator import skinmatch_orchestrator
from app.schemas.tracking import (
    SkinDailyLogResponse,
    SkinDailyLogCreate,
    EffectivenessSummary
)

router = APIRouter(tags=["Daily Tracking & Effectiveness"])


@router.post("/tracking/daily", response_model=SkinDailyLogResponse)
async def submit_daily_tracking(
    log_date_str: Optional[str] = Form(None),
    observations_json: str = Form(...),
    products_used_json: Optional[str] = Form("[]"),
    products_skipped_json: Optional[str] = Form("[]"),
    irritation_report: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        user_observations = json.loads(observations_json)
        products_used = json.loads(products_used_json)
        products_skipped = json.loads(products_skipped_json)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON format for observations or products.")

    target_date = date.fromisoformat(log_date_str) if log_date_str else date.today()

    object_key = None
    if image:
        content = await image.read()
        object_key = image_storage.upload_image(
            file_bytes=content,
            content_type=image.content_type or "image/jpeg",
            user_id=current_user.id,
            category="daily_tracking"
        )

    # Invoke Central LangGraph Orchestrator
    initial_state = {
        "request_id": str(uuid.uuid4()),
        "user_id": str(current_user.id),
        "request_type": "daily_tracking",
        "daily_tracking_input": {
            "log_date": target_date.isoformat(),
            "user_observations": user_observations,
            "products_used": products_used,
            "products_skipped": products_skipped,
            "irritation_report": irritation_report
        },
        "errors": [],
        "completed_steps": []
    }

    final_state = await skinmatch_orchestrator.ainvoke(
        initial_state,
        config={"configurable": {"db": db}}
    )

    tracking_res = final_state.get("daily_tracking_result") or {}

    repo = TrackingRepository(db)
    saved = await repo.create_log(
        user_id=current_user.id,
        log_date=target_date,
        user_observations=user_observations,
        image_analysis_json=tracking_res,
        products_used_ids=products_used,
        products_skipped_ids=products_skipped,
        image_object_key=object_key,
        irritation_report=irritation_report
    )

    presigned_url = image_storage.get_presigned_url(object_key) if object_key else None

    return SkinDailyLogResponse(
        id=saved.id,
        user_id=saved.user_id,
        image_object_key=saved.image_object_key,
        image_url=presigned_url,
        user_observations=saved.user_observations,
        image_analysis_json=saved.image_analysis_json,
        products_used_ids=saved.products_used_ids,
        products_skipped_ids=saved.products_skipped_ids,
        irritation_report=saved.irritation_report,
        log_date=saved.log_date,
        recorded_at=saved.recorded_at
    )


@router.get("/tracking/history", response_model=List[SkinDailyLogResponse])
async def get_tracking_history(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    repo = TrackingRepository(db)
    records = await repo.get_history(current_user.id)
    return [
        SkinDailyLogResponse(
            id=r.id,
            user_id=r.user_id,
            image_object_key=r.image_object_key,
            image_url=image_storage.get_presigned_url(r.image_object_key) if r.image_object_key else None,
            user_observations=r.user_observations,
            image_analysis_json=r.image_analysis_json,
            products_used_ids=r.products_used_ids,
            products_skipped_ids=r.products_skipped_ids,
            irritation_report=r.irritation_report,
            log_date=r.log_date,
            recorded_at=r.recorded_at
        )
        for r in records
    ]


@router.get("/effectiveness/overview", response_model=EffectivenessSummary)
async def get_effectiveness_overview(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    initial_state = {
        "request_id": str(uuid.uuid4()),
        "user_id": str(current_user.id),
        "request_type": "effectiveness",
        "errors": [],
        "completed_steps": []
    }

    final_state = await skinmatch_orchestrator.ainvoke(
        initial_state,
        config={"configurable": {"db": db}}
    )

    res = final_state.get("effectiveness_result") or {}
    return EffectivenessSummary(
        analysis_period=res.get("analysis_period", "Current tracking period"),
        tracking_days_count=res.get("tracking_days_count", 0),
        product_evaluations=res.get("product_evaluations", []),
        observed_trends=res.get("observed_trends", []),
        concerns_summary=res.get("concerns_summary", {}),
        limitations=res.get("limitations", []),
        disclaimer=res.get("disclaimer", "Recorded observations reflect cosmetic estimates.")
    )

