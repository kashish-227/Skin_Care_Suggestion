import uuid
from typing import List, Optional
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.routine import SkinRoutine


class RoutineRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_active_routine(self, user_id: uuid.UUID) -> Optional[SkinRoutine]:
        stmt = select(SkinRoutine).where(
            SkinRoutine.user_id == user_id,
            SkinRoutine.is_active == True
        ).order_by(desc(SkinRoutine.created_at)).limit(1)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_id(self, routine_id: uuid.UUID, user_id: uuid.UUID) -> Optional[SkinRoutine]:
        stmt = select(SkinRoutine).where(
            SkinRoutine.id == routine_id,
            SkinRoutine.user_id == user_id
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_routines(self, user_id: uuid.UUID) -> List[SkinRoutine]:
        stmt = select(SkinRoutine).where(
            SkinRoutine.user_id == user_id
        ).order_by(desc(SkinRoutine.created_at))
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def save_new_routine(
        self,
        user_id: uuid.UUID,
        routine_name: str,
        morning_steps: list,
        evening_steps: list,
        guidance_notes: Optional[str] = None
    ) -> SkinRoutine:
        # Determine next version
        active = await self.get_active_routine(user_id)
        next_version = (active.version + 1) if active else 1
        
        # Deactivate old routines
        if active:
            active.is_active = False

        new_routine = SkinRoutine(
            user_id=user_id,
            routine_name=routine_name,
            morning_steps=morning_steps,
            evening_steps=evening_steps,
            version=next_version,
            is_active=True,
            guidance_notes=guidance_notes
        )
        self.db.add(new_routine)
        await self.db.flush()
        await self.db.refresh(new_routine)
        return new_routine

