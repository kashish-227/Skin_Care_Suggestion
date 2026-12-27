import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class RoutineStep(BaseModel):
    step_number: int
    step_name: str # e.g. "Step 1: Gentle Cleanser"
    product_type: str # e.g. "Cleanser"
    recommended_product_name: Optional[str] = None
    brand: Optional[str] = None
    frequency: str = "Daily"
    purpose: str
    cautions: Optional[str] = None
    how_to_apply: Optional[str] = None


class SkinRoutineGenerateRequest(BaseModel):
    routine_name: Optional[str] = "My Personalized Routine"
    focus_areas: Optional[List[str]] = None
    include_existing_products: bool = True


class SkinRoutineUpdate(BaseModel):
    routine_name: Optional[str] = None
    morning_steps: Optional[List[RoutineStep]] = None
    evening_steps: Optional[List[RoutineStep]] = None
    guidance_notes: Optional[str] = None
    is_active: Optional[bool] = None


class SkinRoutineResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    routine_name: str
    morning_steps: List[RoutineStep]
    evening_steps: List[RoutineStep]
    version: int
    is_active: bool
    guidance_notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

