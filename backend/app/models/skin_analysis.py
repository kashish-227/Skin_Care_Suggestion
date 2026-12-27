import uuid
from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy import String, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base


class SkinAnalysis(Base):
    __tablename__ = "skin_analyses"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False
    )
    image_object_key: Mapped[str] = mapped_column(String(500), nullable=False)
    image_quality: Mapped[str] = mapped_column(String(50), default="unknown", nullable=False) # good, medium, poor
    confidence: Mapped[str] = mapped_column(String(50), default="medium", nullable=False) # low, medium, high
    analysis_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, index=True, nullable=False
    )

    user = relationship("User", back_populates="analyses")

