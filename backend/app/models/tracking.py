import uuid
from datetime import datetime, date
from typing import Optional, Dict, Any
from sqlalchemy import String, DateTime, Date, ForeignKey, JSON, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base


class SkinDailyLog(Base):
    __tablename__ = "skin_daily_logs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False
    )
    image_object_key: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    user_observations: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False) # e.g. {"dryness": 3, "shine": 2, "redness": 1, "notes": "..."}
    image_analysis_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    products_used_ids: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    products_skipped_ids: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    irritation_report: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    log_date: Mapped[date] = mapped_column(Date, default=date.today, index=True, nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    user = relationship("User", back_populates="daily_logs")

