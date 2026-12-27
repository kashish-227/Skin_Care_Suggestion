import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class ImageQualityDetails(BaseModel):
    quality_tier: str = Field(..., description="good, medium, poor, unusable")
    is_valid: bool = Field(True, description="Whether photograph meets minimum analysis standards")
    blur_score: float = Field(..., description="Laplacian variance sharpness measurement")
    is_blurry: bool = Field(False)
    mean_brightness: float = Field(..., description="0 to 255 grayscale brightness average")
    exposure_status: str = Field(..., description="normal, underexposed, overexposed")
    warnings: List[str] = Field(default_factory=list)
    actionable_guidance: List[str] = Field(default_factory=list)


class FaceGeometryDetails(BaseModel):
    face_detected: bool = Field(True)
    estimated_face_shape: str = Field(..., description="Oval, Round, Square, Heart, Diamond, Oblong, Uncertain")
    face_shape_confidence: float = Field(..., ge=0.0, le=1.0)
    confidence_tier: str = Field(..., description="high, medium, low")
    proportions: Dict[str, float] = Field(
        default_factory=dict,
        description="Ratios including length_to_width_ratio, forehead_to_jaw_ratio, cheek_to_jaw_ratio"
    )
    dimensions_summary: Dict[str, float] = Field(default_factory=dict)
    rationale: str = Field("", description="Geometric explanation for face-shape classification")


class RegionSpecificObservation(BaseModel):
    region: str = Field(..., description="forehead, nose, left_cheek, right_cheek, chin, under_eye, general")
    observation_type: str = Field(..., description="visible_shine, apparent_dryness, redness, uneven_texture, visible_spots, fine_lines")
    intensity: str = Field("mild", description="mild, moderate, pronounced")
    description: str = Field(..., description="Non-medical, descriptive cosmetic observation")
    confidence: str = Field("medium", description="high, medium, low")
    limitations: List[str] = Field(default_factory=list)


class TextureObservation(BaseModel):
    region: str
    roughness_score: float
    description: str
    confidence: str = "medium"


class VisibleSpotObservation(BaseModel):
    region: str
    spot_coverage_percentage: float
    description: str
    confidence: str = "medium"


class RednessObservation(BaseModel):
    region: str
    redness_index: float
    description: str
    confidence: str = "medium"


class ComprehensiveSkinAnalysisResult(BaseModel):
    image_quality: ImageQualityDetails
    face_geometry: FaceGeometryDetails
    estimated_face_shape: str
    skin_tone_estimate: str
    undertone_estimate: str
    apparent_skin_type: str = Field("combination", description="oily, dry, combination, normal, uncertain")
    skin_region_observations: List[RegionSpecificObservation] = Field(default_factory=list)
    texture_observations: List[TextureObservation] = Field(default_factory=list)
    visible_spot_observations: List[VisibleSpotObservation] = Field(default_factory=list)
    redness_observations: List[RednessObservation] = Field(default_factory=list)
    overall_uncertainty: str = Field("low", description="low, medium, high")
    user_reported_information: Dict[str, Any] = Field(default_factory=dict)
    recommendations: List[str] = Field(default_factory=list)
    limitations: List[str] = Field(default_factory=list)
    analysis_timestamp: datetime = Field(default_factory=datetime.utcnow)
    disclaimer: str = (
        "This cosmetic face and skin analysis provides approximate observations based on optical landmarks and computer-vision telemetry. "
        "It is not a clinical or medical diagnosis. Please consult a board-certified dermatologist for medical skin conditions."
    )


class SkinAnalysisResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    image_object_key: str
    image_url: Optional[str] = None
    image_quality: str
    confidence: str
    analysis: ComprehensiveSkinAnalysisResult
    created_at: datetime

    class Config:
        from_attributes = True
