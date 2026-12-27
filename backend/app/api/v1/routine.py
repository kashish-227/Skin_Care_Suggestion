import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.repositories.routine_repository import RoutineRepository
from app.agents.orchestrator import skinmatch_orchestrator
from app.schemas.routine import (
    SkinRoutineResponse,
    SkinRoutineGenerateRequest,
    SkinRoutineUpdate,
    RoutineStep
)

router = APIRouter(prefix="/routine", tags=["Skincare Routine"])


@router.get("", response_model=Optional[SkinRoutineResponse])
async def get_active_routine(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    repo = RoutineRepository(db)
    routine = await repo.get_active_routine(current_user.id)
    if not routine:
        return None
    return routine


@router.post("/generate", response_model=SkinRoutineResponse)
async def generate_routine(
    req: SkinRoutineGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    initial_state = {
        "request_id": str(uuid.uuid4()),
        "user_id": str(current_user.id),
        "request_type": "routine_generation",
        "errors": [],
        "completed_steps": []
    }

    final_state = await skinmatch_orchestrator.ainvoke(
        initial_state,
        config={"configurable": {"db": db}}
    )

    gen = final_state.get("generated_routine") or {}
    morning_steps = gen.get("morning_steps") or []
    evening_steps = gen.get("evening_steps") or []
    guidance = gen.get("guidance_notes")

    repo = RoutineRepository(db)
    new_routine = await repo.save_new_routine(
        user_id=current_user.id,
        routine_name=req.routine_name or "Personalized Routine",
        morning_steps=morning_steps,
        evening_steps=evening_steps,
        guidance_notes=guidance
    )

    return new_routine


@router.put("/{routine_id}", response_model=SkinRoutineResponse)
async def update_routine(
    routine_id: uuid.UUID,
    data: SkinRoutineUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    repo = RoutineRepository(db)
    routine = await repo.get_by_id(routine_id, current_user.id)
    if not routine:
        raise HTTPException(status_code=404, detail="Routine not found.")

    if data.routine_name is not None:
        routine.routine_name = data.routine_name
    if data.morning_steps is not None:
        routine.morning_steps = [s.model_dump() for s in data.morning_steps]
    if data.evening_steps is not None:
        routine.evening_steps = [s.model_dump() for s in data.evening_steps]
    if data.guidance_notes is not None:
        routine.guidance_notes = data.guidance_notes
    if data.is_active is not None:
        routine.is_active = data.is_active

    await db.flush()
    await db.refresh(routine)
    return routine

