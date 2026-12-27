import uuid
from datetime import date, datetime
from typing import List, Optional
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.tracking import SkinDailyLog


class TrackingRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_log(
        self,
        user_id: uuid.UUID,
        log_date: date,
        user_observations: dict,
        image_analysis_json: dict,
        products_used_ids: list,
        products_skipped_ids: list,
        image_object_key: Optional[str] = None,
        irritation_report: Optional[str] = None
    ) -> SkinDailyLog:
        # Check if log for this date already exists
        stmt = select(SkinDailyLog).where(
            SkinDailyLog.user_id == user_id,
            SkinDailyLog.log_date == log_date
        )
        res = await self.db.execute(stmt)
        existing = res.scalar_one_or_none()
        if existing:
            existing.user_observations = user_observations
            existing.image_analysis_json = image_analysis_json
            existing.products_used_ids = products_used_ids
            existing.products_skipped_ids = products_skipped_ids
            if image_object_key:
                existing.image_object_key = image_object_key
            if irritation_report:
                existing.irritation_report = irritation_report
            await self.db.flush()
            await self.db.refresh(existing)
            return existing

        log = SkinDailyLog(
            user_id=user_id,
            log_date=log_date,
            user_observations=user_observations,
            image_analysis_json=image_analysis_json,
            products_used_ids=products_used_ids,
            products_skipped_ids=products_skipped_ids,
            image_object_key=image_object_key,
            irritation_report=irritation_report
        )
        self.db.add(log)
        await self.db.flush()
        await self.db.refresh(log)
        return log

    async def get_by_id(self, log_id: uuid.UUID, user_id: uuid.UUID) -> Optional[SkinDailyLog]:
        stmt = select(SkinDailyLog).where(
            SkinDailyLog.id == log_id,
            SkinDailyLog.user_id == user_id
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_history(self, user_id: uuid.UUID, limit: int = 60) -> List[SkinDailyLog]:
        stmt = select(SkinDailyLog).where(
            SkinDailyLog.user_id == user_id
        ).order_by(desc(SkinDailyLog.log_date)).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

