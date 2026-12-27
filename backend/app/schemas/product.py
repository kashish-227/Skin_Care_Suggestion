import uuid
from datetime import datetime, date
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, HttpUrl


class DiscoveredProductBase(BaseModel):
    product_name: str
    brand: str
    category: str
    description: Optional[str] = None
    ingredient_data: Dict[str, Any] = Field(default_factory=dict)
    source_url: Optional[str] = None
    retailer_url: Optional[str] = None
    price: Optional[float] = None
    currency: Optional[str] = "USD"
    verification_status: str = "verified"


class DiscoveredProductResponse(DiscoveredProductBase):
    id: uuid.UUID
    retrieved_at: datetime
    expires_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ProductResearchRequest(BaseModel):
    category: str = Field(..., example="moisturizer") # cleanser, moisturizer, sunscreen, serum, lip care
    skincare_goal: Optional[str] = Field(None, example="hydrating without clogging pores")
    max_results: int = Field(5, ge=1, le=10)


class ProductRecommendationItem(BaseModel):
    product: DiscoveredProductResponse
    recommendation_reason: str
    pros: List[str] = Field(default_factory=list)
    cautions: List[str] = Field(default_factory=list)
    suitability_match: str


class ProductResearchResponse(BaseModel):
    research_id: str
    category: str
    recommendations: List[ProductRecommendationItem]
    ingredients_reviewed: List[str] = Field(default_factory=list)
    safety_notes: List[str] = Field(default_factory=list)
    total_found: int


# User Products (Personal Product Library)
class UserProductCreate(BaseModel):
    product_name: str
    brand: str
    category: str
    ingredients: Optional[str] = None
    start_date: Optional[date] = None
    usage_frequency: Optional[str] = "Daily morning & evening"
    status: str = "active"
    notes: Optional[str] = None


class UserProductUpdate(BaseModel):
    product_name: Optional[str] = None
    brand: Optional[str] = None
    category: Optional[str] = None
    ingredients: Optional[str] = None
    start_date: Optional[date] = None
    usage_frequency: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None


class UserProductResponse(UserProductCreate):
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime

    class Config:
        from_attributes = True


class ProductUsageLogCreate(BaseModel):
    usage_date: date = Field(default_factory=date.today)
    used: bool = True
    reaction_report: Optional[str] = None
    notes: Optional[str] = None


class ProductUsageLogResponse(ProductUsageLogCreate):
    id: uuid.UUID
    user_id: uuid.UUID
    user_product_id: uuid.UUID

    class Config:
        from_attributes = True

