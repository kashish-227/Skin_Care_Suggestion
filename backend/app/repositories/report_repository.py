import uuid
from datetime import date
from typing import List, Optional
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.report import ProgressReport


class ReportRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def save_report(
        self,
        user_id: uuid.UUID,
        report_type: str,
        period_start: date,
        period_end: date,
        report_json: dict
    ) -> ProgressReport:
        report = ProgressReport(
            user_id=user_id,
            report_type=report_type,
            period_start=period_start,
            period_end=period_end,
            report_json=report_json
        )
        self.db.add(report)
        await self.db.flush()
        await self.db.refresh(report)
        return report

    async def get_latest_report(self, user_id: uuid.UUID, report_type: str) -> Optional[ProgressReport]:
        stmt = select(ProgressReport).where(
            ProgressReport.user_id == user_id,
            ProgressReport.report_type == report_type
        ).order_by(desc(ProgressReport.created_at)).limit(1)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_reports(self, user_id: uuid.UUID, limit: int = 20) -> List[ProgressReport]:
        stmt = select(ProgressReport).where(
            ProgressReport.user_id == user_id
        ).order_by(desc(ProgressReport.created_at)).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

