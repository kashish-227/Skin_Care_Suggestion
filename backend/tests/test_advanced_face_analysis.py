import pytest
import cv2
import numpy as np

from app.tools.cv_quality import ImageQualityAssessor
from app.tools.face_geometry import FaceGeometryAnalyzer
from app.tools.skin_segmentation import SkinRegionSegmenter
from app.tools.skin_features import SkinFeatureExtractor
from app.agents.skin_analysis.agent import SkinAnalysisAgent
from app.agents.orchestrator import skinmatch_orchestrator


def _generate_synthetic_face(
    width=500, 
    height=500, 
    blur=False, 
    brightness="normal",
    face_color=(180, 205, 240) # Fair-medium warm BGR
) -> bytes:
    img = np.full((height, width, 3), (245, 245, 245), dtype=np.uint8)

    # Lighting adjustment
    if brightness == "dark":
        face_color = (25, 30, 35)
        img = np.full((height, width, 3), (20, 20, 20), dtype=np.uint8)
    elif brightness == "overexposed":
        face_color = (250, 252, 255)
        img = np.full((height, width, 3), (250, 250, 250), dtype=np.uint8)

    # Head oval
    center = (width // 2, height // 2)
    axes = (int(width * 0.28), int(height * 0.38))
    cv2.ellipse(img, center, axes, 0, 0, 360, face_color, -1)

    # Eyes
    eye_y = int(height * 0.42)
    left_x = int(width * 0.39)
    right_x = int(width * 0.61)
    eye_r = max(4, int(width * 0.035))

    cv2.circle(img, (left_x, eye_y), eye_r, (255, 255, 255), -1)
    cv2.circle(img, (left_x, eye_y), eye_r // 2, (60, 40, 30), -1)
    cv2.circle(img, (right_x, eye_y), eye_r, (255, 255, 255), -1)
    cv2.circle(img, (right_x, eye_y), eye_r // 2, (60, 40, 30), -1)

    # Eyebrows
    cv2.line(img, (left_x - 20, eye_y - 20), (left_x + 20, eye_y - 22), (40, 30, 20), 4)
    cv2.line(img, (right_x - 20, eye_y - 22), (right_x + 20, eye_y - 20), (40, 30, 20), 4)

    # Mouth
    mouth_y = int(height * 0.68)
    cv2.ellipse(img, (width // 2, mouth_y), (int(width * 0.08), int(height * 0.03)), 0, 0, 360, (120, 100, 200), -1)

    if blur:
        img = cv2.GaussianBlur(img, (31, 31), 0)

    _, encoded = cv2.imencode('.jpg', img)
    return encoded.tobytes()


class TestImageQualityAssessment:
    def test_resolution_rejection(self):
        low_res = np.zeros((100, 100, 3), dtype=np.uint8)
        _, enc = cv2.imencode('.jpg', low_res)
        res = ImageQualityAssessor.assess_quality(enc.tobytes())
        assert res["is_valid"] is False
        assert res["quality_tier"] == "poor"
        assert any("resolution is too low" in w for w in res["warnings"])

    def test_blur_detection(self):
        blurry_bytes = _generate_synthetic_face(blur=True)
        res = ImageQualityAssessor.assess_quality(blurry_bytes)
        assert res["metrics"]["is_blurry"] is True
        assert res["metrics"]["blur_score"] < 85.0
        assert any("blur" in w.lower() or "softness" in w.lower() for w in res["warnings"])

    def test_underexposure_detection(self):
        dark_bytes = _generate_synthetic_face(brightness="dark")
        res = ImageQualityAssessor.assess_quality(dark_bytes)
        assert res["metrics"]["exposure_status"] == "underexposed"
        assert res["metrics"]["mean_brightness"] < 50.0

    def test_good_quality_acceptance(self):
        good_bytes = _generate_synthetic_face()
        res = ImageQualityAssessor.assess_quality(good_bytes)
        assert res["is_valid"] is True
        assert res["quality_tier"] in ["good", "medium"]


class TestFaceGeometryAndSegmentation:
    def test_non_face_rejection(self):
        blank = np.zeros((400, 400, 3), dtype=np.uint8)
        _, enc = cv2.imencode('.jpg', blank)
        res = FaceGeometryAnalyzer.analyze_face(enc.tobytes())
        assert res["face_detected"] is False
        assert res["classification"]["estimated_face_shape"] == "Uncertain"

    def test_face_detection_and_ratios(self):
        face_bytes = _generate_synthetic_face()
        res = FaceGeometryAnalyzer.analyze_face(face_bytes)
        assert res["face_detected"] is True
        assert res["landmarks_count"] > 400
        assert res["classification"]["estimated_face_shape"] in [
            "Oval", "Round", "Square", "Heart", "Diamond", "Oblong"
        ]
        assert "length_to_width_ratio" in res["proportions"]

    def test_skin_region_segmentation(self):
        face_bytes = _generate_synthetic_face()
        geom = FaceGeometryAnalyzer.analyze_face(face_bytes)
        assert geom["face_detected"] is True

        np_arr = np.frombuffer(face_bytes, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        masks = SkinRegionSegmenter.create_region_masks(img, geom["raw_landmarks"])

        expected_regions = ["forehead", "nose", "left_cheek", "right_cheek", "chin", "under_eye"]
        for r in expected_regions:
            assert r in masks
            assert np.sum(masks[r] > 0) > 0

    def test_skin_feature_extraction(self):
        face_bytes = _generate_synthetic_face()
        geom = FaceGeometryAnalyzer.analyze_face(face_bytes)
        np_arr = np.frombuffer(face_bytes, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        masks = SkinRegionSegmenter.create_region_masks(img, geom["raw_landmarks"])

        features = SkinFeatureExtractor.extract_features(img, masks)
        assert "tone_analysis" in features
        assert features["tone_analysis"]["skin_tone_estimate"] in ["fair", "light", "medium", "tan", "deep"]
        assert features["tone_analysis"]["undertone_estimate"] in ["warm", "cool", "neutral"]
        assert "forehead" in features["regions"]
        assert "shine_percentage" in features["regions"]["forehead"]


@pytest.mark.asyncio
class TestEndToEndPipelineIntegration:
    async def test_image_analysis_to_routine_orchestration(self):
        face_bytes = _generate_synthetic_face()
        initial_state = {
            "request_id": "test-e2e-scan-1",
            "user_id": "00000000-0000-0000-0000-000000000001",
            "request_type": "skin_analysis",
            "image_bytes": face_bytes,
            "generate_routine_after_analysis": True,
            "research_query": {"category": "moisturizer"},
            "user_profile": {
                "skin_type": "combination",
                "concerns": ["uneven texture", "visible shine"],
                "sensitivities": ["fragrance"]
            },
            "errors": [],
            "completed_steps": []
        }

        # Run orchestrator
        final_state = await skinmatch_orchestrator.ainvoke(initial_state)

        # 1. Image analysis completed
        assert "skin_analysis_completed" in final_state["completed_steps"]
        analysis = final_state.get("analysis_output", {})
        assert analysis.get("estimated_face_shape") in ["Oval", "Round", "Square", "Heart", "Diamond", "Oblong", "Uncertain"]
        assert "skin_region_observations" in analysis

        # 2. Flowed into product research, safety, and routine
        assert "product_research_completed" in final_state["completed_steps"]
        assert "safety_review_completed" in final_state["completed_steps"]
        assert "routine_generation_completed" in final_state["completed_steps"]

        routine = final_state.get("generated_routine", {})
        assert "morning_steps" in routine
        assert "evening_steps" in routine
        assert len(routine["morning_steps"]) > 0
        assert len(routine["evening_steps"]) > 0

