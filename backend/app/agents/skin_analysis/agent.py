import io
import json
import base64
from datetime import datetime
from typing import Dict, Any, List, Optional
import cv2
import numpy as np

from app.agents.state import SkinMatchState
from app.agents.llm.provider_factory import LLMProviderFactory
from app.services.image_storage_service import image_storage
from app.tools.cv_quality import ImageQualityAssessor
from app.tools.face_geometry import FaceGeometryAnalyzer
from app.tools.skin_segmentation import SkinRegionSegmenter
from app.tools.skin_features import SkinFeatureExtractor
from app.schemas.skin_analysis import (
    ComprehensiveSkinAnalysisResult,
    ImageQualityDetails,
    FaceGeometryDetails,
    RegionSpecificObservation,
    TextureObservation,
    VisibleSpotObservation,
    RednessObservation
)
from app.core.logging import logger


class SkinAnalysisAgent:
    """
    Advanced multi-stage computer-vision and multimodal skin analysis agent.
    1. Image Quality Assessment (resolution, blur, lighting, exposure)
    2. 478 MediaPipe Facial Landmark & Deterministic Geometric Face-Shape Analysis
    3. Facial Skin Region Segmentation (Forehead, Nose, Cheeks, Chin, Under-Eye)
    4. Quantitative Computer-Vision Feature Extraction (Shine, Redness, Roughness, Spots, ITA Tone)
    5. Contextual Multimodal Vision Interpretation with Gemini 1.5 Flash
    6. Integration with authenticated user profile and downstream routine agents
    """

    @classmethod
    async def analyze(cls, state: SkinMatchState) -> Dict[str, Any]:
        image_bytes = state.get("image_bytes")
        image_key = state.get("image_object_key")

        if not image_bytes and image_key:
            image_bytes = image_storage.get_image_bytes(image_key)

        if not image_bytes:
            return cls._build_rejection_state(
                "No image data provided for face analysis.",
                ["Please upload a valid photograph of your face."]
            )

        # Stage 1: Computer Vision Quality Assessment
        quality_eval = ImageQualityAssessor.assess_quality(image_bytes)
        quality_tier = quality_eval["quality_tier"]
        quality_metrics = quality_eval.get("metrics", {})

        if not quality_eval["is_valid"] or quality_tier == "unusable":
            return cls._build_rejection_state(
                "Photograph quality is insufficient for dependable skin analysis.",
                quality_eval["actionable_guidance"],
                warnings=quality_eval["warnings"],
                metrics=quality_metrics
            )

        # Decode image to numpy BGR
        np_arr = np.frombuffer(image_bytes, np.uint8)
        img_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

        # Stage 2: MediaPipe 3D Landmark & Geometric Face Analysis
        geom = FaceGeometryAnalyzer.analyze_face(image_bytes)
        if not geom.get("face_detected"):
            return cls._build_rejection_state(
                geom.get("error", "No frontal human face was identified in the photograph."),
                [geom.get("actionable_guidance", "Ensure your face is well-lit, directly facing camera, without heavy obstruction.")],
                warnings=quality_eval["warnings"],
                metrics=quality_metrics
            )

        classification = geom["classification"]
        proportions = geom["proportions"]
        dimensions = geom["dimensions"]
        landmarks = geom["raw_landmarks"]

        # Stage 3: Anatomical Skin Region Segmentation
        region_masks = SkinRegionSegmenter.create_region_masks(img_bgr, landmarks)

        # Stage 4: Localized Computer-Vision Feature Extraction
        cv_features = SkinFeatureExtractor.extract_features(img_bgr, region_masks)
        tone_info = cv_features["tone_analysis"]
        region_stats = cv_features["regions"]

        # Build baseline CV-derived observations
        region_obs: List[Dict[str, Any]] = []
        texture_obs: List[Dict[str, Any]] = []
        spot_obs: List[Dict[str, Any]] = []
        redness_obs: List[Dict[str, Any]] = []

        for r_name, r_data in region_stats.items():
            formatted_name = r_name.replace("_", " ").title()

            # Shine / Sebum proxy
            if r_data["shine_percentage"] > 15.0:
                intensity = "pronounced" if r_data["shine_percentage"] > 35.0 else "mild"
                region_obs.append({
                    "region": r_name,
                    "observation_type": "visible_shine",
                    "intensity": intensity,
                    "description": f"Visible surface shine ({r_data['shine_percentage']}%) detected in the {formatted_name} area.",
                    "confidence": "high",
                    "limitations": quality_eval["warnings"]
                })

            # Redness / Erythema proxy
            if r_data["mean_redness_index"] > 133.0:
                intensity = "moderate" if r_data["mean_redness_index"] > 138.0 else "mild"
                desc = f"Localized surface redness noted on the {formatted_name} (index: {r_data['mean_redness_index']})."
                region_obs.append({
                    "region": r_name,
                    "observation_type": "redness",
                    "intensity": intensity,
                    "description": desc,
                    "confidence": "medium",
                    "limitations": quality_eval["warnings"]
                })
                redness_obs.append({
                    "region": r_name,
                    "redness_index": r_data["mean_redness_index"],
                    "description": desc,
                    "confidence": "medium"
                })

            # Texture Roughness
            if r_data["texture_roughness_score"] > 8.0:
                t_desc = f"Surface texture irregularities and pore visibility detected on the {formatted_name}."
                texture_obs.append({
                    "region": r_name,
                    "roughness_score": r_data["texture_roughness_score"],
                    "description": t_desc,
                    "confidence": "medium"
                })

            # Dark Spots / Pigmentation
            if r_data["dark_spot_percentage"] > 4.0:
                s_desc = f"Localized areas of uneven darker pigmentation ({r_data['dark_spot_percentage']}%) noted across the {formatted_name}."
                spot_obs.append({
                    "region": r_name,
                    "spot_coverage_percentage": r_data["dark_spot_percentage"],
                    "description": s_desc,
                    "confidence": "medium"
                })

        # Stage 5: Multimodal Vision Interpretation with User Profile Integration
        user_profile = state.get("user_profile") or {}
        user_skin_type = user_profile.get("skin_type") or "combination"
        user_concerns = user_profile.get("concerns") or []
        user_sensitivities = user_profile.get("sensitivities") or []

        vision_model = LLMProviderFactory.get_vision_model()
        final_recommendations: List[str] = []
        limitations: List[str] = list(quality_eval["warnings"])

        if vision_model:
            try:
                _, jpeg_buf = cv2.imencode(".jpg", img_bgr)
                b64_img = base64.b64encode(jpeg_buf).decode("utf-8")
                mime = "image/jpeg"

                cv_context_summary = {
                    "estimated_face_shape": classification["estimated_face_shape"],
                    "proportions": proportions,
                    "skin_tone_ita": tone_info["skin_tone_estimate"],
                    "undertone": tone_info["undertone_estimate"],
                    "region_observations_detected": [o["description"] for o in region_obs],
                    "user_reported_skin_type": user_skin_type,
                    "user_reported_concerns": user_concerns,
                    "user_reported_sensitivities": user_sensitivities
                }

                prompt = (
                    "You are the advanced SkinMatch AI Vision Interpretation Specialist. "
                    "You analyze visible facial attributes, geometric landmarks, and regional skin observations. "
                    "STRICT RULES:\n"
                    "1. Absolutely DO NOT diagnose medical conditions (e.g., acne vulgaris, rosacea, melasma, eczema, dermatitis). "
                    "Use neutral non-medical terminology like 'visible darker spots', 'apparent surface redness', 'visible shine', 'uneven surface texture'.\n"
                    "2. The face shape was ALREADY deterministically calculated by MediaPipe landmarks as: "
                    f"'{classification['estimated_face_shape']}' (confidence: {classification['confidence_score']}). Keep this face shape.\n"
                    "3. Combine the computer-vision telemetry with the user's self-reported profile.\n"
                    "4. Return strictly a JSON object with keys: "
                    "'apparent_skin_type' (oily, dry, combination, normal), "
                    "'recommendations' (list of 3-5 concise cosmetic skincare routine tips addressing observations), "
                    "'additional_observations' (list of {region, observation_type, intensity, description, confidence}), "
                    "'limitations' (list of limitations such as lighting or angle).\n"
                    f"CV Telemetry Context:\n{json.dumps(cv_context_summary)}\n"
                    "Output JSON only, no markdown ticks."
                )

                messages = [
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": f"data:{mime};base64,{b64_img}"}
                        ]
                    }
                ]
                response = await vision_model.ainvoke(messages)
                content = response.content
                if isinstance(content, str):
                    clean = content.replace("```json", "").replace("```", "").strip()
                    llm_data = json.loads(clean)
                    if "recommendations" in llm_data:
                        final_recommendations = llm_data["recommendations"]
                    if "limitations" in llm_data and isinstance(llm_data["limitations"], list):
                        for lim in llm_data["limitations"]:
                            if lim not in limitations:
                                limitations.append(lim)
                    if "additional_observations" in llm_data and isinstance(llm_data["additional_observations"], list):
                        for add_obs in llm_data["additional_observations"]:
                            region_obs.append(add_obs)
            except Exception as e:
                logger.warning(f"Multimodal vision interpretation fallback to rule-based synthesis: {e}")

        # Default recommendations if LLM call was bypassed
        if not final_recommendations:
            final_recommendations = [
                f"Support your {tone_info['skin_tone_estimate']} skin with broad-spectrum daily SPF 30+ to protect against photo-damage and uneven tone.",
                "Use a gentle non-stripping cleanser twice daily to balance T-zone shine while preserving cheek moisture.",
                "Incorporate a hydrating niacinamide or ceramide serum to support natural skin barrier resilience.",
                "Introduce any new targeted serums one at a time and perform a 24-hour patch test before full application."
            ]

        # Construct Comprehensive Structured Output
        image_quality_obj = ImageQualityDetails(
            quality_tier=quality_tier,
            is_valid=quality_eval["is_valid"],
            blur_score=quality_metrics.get("blur_score", 100.0),
            is_blurry=quality_metrics.get("is_blurry", False),
            mean_brightness=quality_metrics.get("mean_brightness", 128.0),
            exposure_status=quality_metrics.get("exposure_status", "normal"),
            warnings=quality_eval["warnings"],
            actionable_guidance=quality_eval["actionable_guidance"]
        )

        face_geometry_obj = FaceGeometryDetails(
            face_detected=True,
            estimated_face_shape=classification["estimated_face_shape"],
            face_shape_confidence=classification["confidence_score"],
            confidence_tier=classification["confidence_tier"],
            proportions=proportions,
            dimensions_summary=dimensions,
            rationale=classification["rationale"]
        )

        structured_analysis = ComprehensiveSkinAnalysisResult(
            image_quality=image_quality_obj,
            face_geometry=face_geometry_obj,
            estimated_face_shape=classification["estimated_face_shape"],
            skin_tone_estimate=tone_info["skin_tone_estimate"],
            undertone_estimate=tone_info["undertone_estimate"],
            apparent_skin_type=user_skin_type,
            skin_region_observations=[RegionSpecificObservation(**obs) for obs in region_obs],
            texture_observations=[TextureObservation(**obs) for obs in texture_obs],
            visible_spot_observations=[VisibleSpotObservation(**obs) for obs in spot_obs],
            redness_observations=[RednessObservation(**obs) for obs in redness_obs],
            overall_uncertainty="low" if classification["confidence_score"] > 0.8 else "medium",
            user_reported_information={
                "skin_type": user_skin_type,
                "concerns": user_concerns,
                "sensitivities": user_sensitivities
            },
            recommendations=final_recommendations,
            limitations=limitations,
            analysis_timestamp=datetime.utcnow()
        )

        analysis_dict = structured_analysis.model_dump(mode="json")

        return {
            "analysis_output": analysis_dict,
            "face_geometry": face_geometry_obj.model_dump(),
            "skin_analysis": {
                "image_quality": quality_tier,
                "confidence": classification["confidence_tier"],
                "estimated_face_shape": classification["estimated_face_shape"],
                "skin_tone_estimate": tone_info["skin_tone_estimate"],
                "undertone_estimate": tone_info["undertone_estimate"],
                "apparent_skin_type": user_skin_type,
                "observations": region_obs,
                "analysis": analysis_dict
            },
            "completed_steps": ["skin_analysis_completed"]
        }

    @classmethod
    def _build_rejection_state(
        cls, 
        reason: str, 
        guidance: List[str], 
        warnings: Optional[List[str]] = None,
        metrics: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        metrics = metrics or {}
        warnings = warnings or [reason]
        rejection_res = {
            "image_quality": {
                "quality_tier": "poor",
                "is_valid": False,
                "blur_score": metrics.get("blur_score", 0.0),
                "is_blurry": metrics.get("is_blurry", True),
                "mean_brightness": metrics.get("mean_brightness", 0.0),
                "exposure_status": metrics.get("exposure_status", "underexposed"),
                "warnings": warnings,
                "actionable_guidance": guidance
            },
            "face_geometry": {
                "face_detected": False,
                "estimated_face_shape": "Uncertain",
                "face_shape_confidence": 0.0,
                "confidence_tier": "low",
                "proportions": {},
                "dimensions_summary": {},
                "rationale": reason
            },
            "estimated_face_shape": "Uncertain",
            "skin_tone_estimate": "Uncertain",
            "undertone_estimate": "Uncertain",
            "apparent_skin_type": "Uncertain",
            "skin_region_observations": [],
            "texture_observations": [],
            "visible_spot_observations": [],
            "redness_observations": [],
            "overall_uncertainty": "high",
            "user_reported_information": {},
            "recommendations": [],
            "limitations": warnings,
            "disclaimer": "Analysis could not be generated due to image quality limitations. Please upload a clearer photograph.",
            "analysis_timestamp": datetime.utcnow().isoformat()
        }
        return {
            "errors": [reason],
            "analysis_output": rejection_res,
            "completed_steps": ["skin_analysis_quality_rejected"]
        }
