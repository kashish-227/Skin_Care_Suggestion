import uuid
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class SkinProfileUpdate(BaseModel):
    age_range: Optional[str] = Field(None, example="25-34")
    country: Optional[str] = Field(None, example="United States")
    currency: Optional[str] = Field("USD", example="USD")
    budget: Optional[str] = Field(None, example="$$") # $, $$, $$$
    skin_type: Optional[str] = Field(None, example="combination") # oily, dry, combination, normal, not sure
    concerns: List[str] = Field(default_factory=list, example=["dryness", "visible shine"])
    undertone_estimate: Optional[str] = Field(None, example="neutral")
    sensitivities: List[str] = Field(default_factory=list, example=["fragrance", "niacinamide"])


class SkinProfileResponse(SkinProfileUpdate):
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

