import uuid
from datetime import datetime, date
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class SkinDailyLogCreate(BaseModel):
    log_date: date = Field(default_factory=date.today)
    user_observations: Dict[str, Any] = Field(
        default_factory=dict,
        example={"dryness": 2, "oiliness": 3, "redness": 1, "breakouts": 0, "notes": "Felt comfortable today"}
    )
    products_used_ids: List[str] = Field(default_factory=list)
    products_skipped_ids: List[str] = Field(default_factory=list)
    irritation_report: Optional[str] = None


class SkinDailyLogResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    image_object_key: Optional[str] = None
    image_url: Optional[str] = None
    user_observations: Dict[str, Any]
    image_analysis_json: Dict[str, Any]
    products_used_ids: List[str]
    products_skipped_ids: List[str]
    irritation_report: Optional[str] = None
    log_date: date
    recorded_at: datetime

    class Config:
        from_attributes = True


class EffectivenessSummary(BaseModel):
    analysis_period: str
    tracking_days_count: int
    product_evaluations: List[Dict[str, Any]]
    observed_trends: List[str]
    concerns_summary: Dict[str, Any]
    limitations: List[str]
    disclaimer: str = (
        "Recorded observations reflect user-reported logs and cosmetic estimates. "
        "Available data cannot scientifically establish that a specific product caused observed changes."
    )

