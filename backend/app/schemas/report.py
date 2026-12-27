import uuid
from datetime import datetime, date
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class ProgressReportResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    report_type: str # "weekly", "monthly"
    period_start: date
    period_end: date
    report_json: Dict[str, Any]
    created_at: datetime

    class Config:
        from_attributes = True

