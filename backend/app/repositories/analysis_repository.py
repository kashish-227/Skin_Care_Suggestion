import uuid
from typing import List, Optional
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.skin_analysis import SkinAnalysis


class AnalysisRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        user_id: uuid.UUID,
        image_object_key: str,
        image_quality: str,
        confidence: str,
        analysis_json: dict
    ) -> SkinAnalysis:
        analysis = SkinAnalysis(
            user_id=user_id,
            image_object_key=image_object_key,
            image_quality=image_quality,
            confidence=confidence,
            analysis_json=analysis_json
        )
        self.db.add(analysis)
        await self.db.flush()
        await self.db.refresh(analysis)
        return analysis

    async def get_by_id(self, analysis_id: uuid.UUID, user_id: uuid.UUID) -> Optional[SkinAnalysis]:
        stmt = select(SkinAnalysis).where(
            SkinAnalysis.id == analysis_id,
            SkinAnalysis.user_id == user_id
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_latest(self, user_id: uuid.UUID) -> Optional[SkinAnalysis]:
        stmt = select(SkinAnalysis).where(
            SkinAnalysis.user_id == user_id
        ).order_by(desc(SkinAnalysis.created_at)).limit(1)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_user(self, user_id: uuid.UUID, limit: int = 20) -> List[SkinAnalysis]:
        stmt = select(SkinAnalysis).where(
            SkinAnalysis.user_id == user_id
        ).order_by(desc(SkinAnalysis.created_at)).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

