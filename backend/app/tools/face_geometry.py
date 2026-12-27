import math
import os
from typing import Dict, Any, List, Optional, Tuple
import cv2
import numpy as np
import mediapipe as mp

BaseOptions = mp.tasks.BaseOptions
FaceLandmarker = mp.tasks.vision.FaceLandmarker
FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

_MODEL_PATH = os.path.abspath(os.path.join(
    os.path.dirname(__file__), "..", "models", "assets", "face_landmarker.task"
))


class FaceGeometryAnalyzer:
    """
    Extracts 478 MediaPipe facial landmarks, checks pose orientation,
    measures key facial dimensions and proportions, and deterministically
    classifies cosmetic face shape.
    """

    # Key landmark indices (MediaPipe Face Mesh)
    IDX_FOREHEAD = 10
    IDX_CHIN = 152
    IDX_LEFT_CHEEK = 234
    IDX_RIGHT_CHEEK = 454
    IDX_LEFT_TEMPLE = 103
    IDX_RIGHT_TEMPLE = 332
    IDX_LEFT_JAW = 172
    IDX_RIGHT_JAW = 397
    IDX_NOSE_TIP = 1
    IDX_LEFT_EYE_OUTER = 33
    IDX_RIGHT_EYE_OUTER = 263
    IDX_LEFT_EYE_INNER = 133
    IDX_RIGHT_EYE_INNER = 362

    @classmethod
    def _get_landmarker(cls) -> FaceLandmarker:
        if not os.path.exists(_MODEL_PATH):
            raise FileNotFoundError(f"MediaPipe face_landmarker.task model not found at {_MODEL_PATH}")
        options = FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=_MODEL_PATH),
            running_mode=VisionRunningMode.IMAGE,
            num_faces=1,
            min_face_detection_confidence=0.5,
            min_face_presence_confidence=0.5
        )
        return FaceLandmarker.create_from_options(options)

    @classmethod
    def analyze_face(cls, image_bytes: bytes) -> Dict[str, Any]:
        np_arr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

        if img is None:
            return {"face_detected": False, "error": "Could not decode image"}

        h, w, _ = img.shape
        rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_img)

        try:
            with cls._get_landmarker() as landmarker:
                result = landmarker.detect(mp_image)
        except Exception as e:
            return {"face_detected": False, "error": f"Landmarker detection failed: {str(e)}"}

        if not result.face_landmarks or len(result.face_landmarks) == 0:
            return {
                "face_detected": False,
                "face_shape": "Uncertain",
                "confidence": "low",
                "classification": {
                    "estimated_face_shape": "Uncertain",
                    "confidence_score": 0.0,
                    "confidence_tier": "low",
                    "rationale": "No human face was identified in the photograph."
                },
                "error": "No human face was identified in the photograph.",
                "actionable_guidance": "Please face the camera directly in good lighting with an unobstructed view."
            }

        landmarks = result.face_landmarks[0]
        pts = np.array([[lm.x * w, lm.y * h, lm.z * w] for lm in landmarks])

        # 1. Orientation / Pose estimation (Roll, Pitch, Yaw)
        # Roll from eye slope
        left_eye = pts[cls.IDX_LEFT_EYE_OUTER]
        right_eye = pts[cls.IDX_RIGHT_EYE_OUTER]
        dx = right_eye[0] - left_eye[0]
        dy = right_eye[1] - left_eye[1]
        roll_deg = math.degrees(math.atan2(dy, dx))

        # Yaw from nose offset relative to cheek mid-point
        cheek_mid_x = (pts[cls.IDX_LEFT_CHEEK][0] + pts[cls.IDX_RIGHT_CHEEK][0]) / 2.0
        nose_x = pts[cls.IDX_NOSE_TIP][0]
        face_half_width = max(1.0, (pts[cls.IDX_RIGHT_CHEEK][0] - pts[cls.IDX_LEFT_CHEEK][0]) / 2.0)
        yaw_ratio = (nose_x - cheek_mid_x) / face_half_width
        approx_yaw_deg = yaw_ratio * 45.0

        is_non_frontal = abs(approx_yaw_deg) > 22.0 or abs(roll_deg) > 18.0

        # 2. Geometric Distance Measurements
        def dist(p1, p2) -> float:
            return float(np.linalg.norm(p1[:2] - p2[:2]))

        face_length = dist(pts[cls.IDX_FOREHEAD], pts[cls.IDX_CHIN])
        cheekbone_width = dist(pts[cls.IDX_LEFT_CHEEK], pts[cls.IDX_RIGHT_CHEEK])
        forehead_width = dist(pts[cls.IDX_LEFT_TEMPLE], pts[cls.IDX_RIGHT_TEMPLE])
        jaw_width = dist(pts[cls.IDX_LEFT_JAW], pts[cls.IDX_RIGHT_JAW])

        # Avoid zero division
        cheekbone_width = max(1.0, cheekbone_width)
        jaw_width = max(1.0, jaw_width)

        # 3. Proportional Ratios
        length_to_width = face_length / cheekbone_width
        forehead_to_jaw = forehead_width / jaw_width
        cheek_to_jaw = cheekbone_width / jaw_width

        # Chin Angle / Sharpness (vectors from chin to left and right jaw)
        v_left = pts[cls.IDX_LEFT_JAW][:2] - pts[cls.IDX_CHIN][:2]
        v_right = pts[cls.IDX_RIGHT_JAW][:2] - pts[cls.IDX_CHIN][:2]
        cos_chin = np.dot(v_left, v_right) / (np.linalg.norm(v_left) * np.linalg.norm(v_right) + 1e-6)
        chin_angle_deg = math.degrees(math.acos(np.clip(cos_chin, -1.0, 1.0)))

        # 4. Deterministic Cosmetic Face Shape Classification
        shape = "Oval"
        confidence_score = 0.85
        rationale = ""

        if is_non_frontal:
            shape = "Uncertain"
            confidence_score = 0.40
            rationale = f"Face is angled ({approx_yaw_deg:.1f}° yaw). Measurements require a direct frontal orientation."
        elif length_to_width > 1.55:
            shape = "Oblong"
            confidence_score = 0.88
            rationale = f"Face length notably exceeds cheekbone width (ratio: {length_to_width:.2f} > 1.55)."
        elif length_to_width < 1.25 and abs(cheek_to_jaw - 1.0) < 0.18 and chin_angle_deg < 95.0:
            shape = "Square"
            confidence_score = 0.86
            rationale = f"Balanced width across forehead, cheekbones, and jaw with angular jaw contour."
        elif length_to_width < 1.25 and chin_angle_deg >= 95.0:
            shape = "Round"
            confidence_score = 0.84
            rationale = f"Face length and cheekbone width are nearly equal (ratio: {length_to_width:.2f}) with soft curved contours."
        elif forehead_to_jaw > 1.20 and cheek_to_jaw > 1.15:
            shape = "Heart"
            confidence_score = 0.87
            rationale = f"Forehead is wider than jawline with tapered chin contour (ratio: {forehead_to_jaw:.2f})."
        elif cheek_to_jaw > 1.22 and cheekbone_width > forehead_width * 1.08:
            shape = "Diamond"
            confidence_score = 0.82
            rationale = f"Cheekbones are widest point with narrower forehead and jawline."
        else:
            shape = "Oval"
            confidence_score = 0.89
            rationale = f"Harmonious proportions (length/width: {length_to_width:.2f}) with gently curving jawline."

        confidence_tier = "high" if confidence_score >= 0.80 else ("medium" if confidence_score >= 0.60 else "low")

        return {
            "face_detected": True,
            "landmarks_count": len(landmarks),
            "pose": {
                "roll_degrees": round(roll_deg, 1),
                "yaw_degrees": round(approx_yaw_deg, 1),
                "is_frontal": not is_non_frontal
            },
            "dimensions": {
                "face_length_px": round(face_length, 1),
                "cheekbone_width_px": round(cheekbone_width, 1),
                "forehead_width_px": round(forehead_width, 1),
                "jaw_width_px": round(jaw_width, 1),
                "chin_angle_degrees": round(chin_angle_deg, 1)
            },
            "proportions": {
                "length_to_width_ratio": round(length_to_width, 2),
                "forehead_to_jaw_ratio": round(forehead_to_jaw, 2),
                "cheek_to_jaw_ratio": round(cheek_to_jaw, 2)
            },
            "classification": {
                "estimated_face_shape": shape,
                "confidence_score": round(confidence_score, 2),
                "confidence_tier": confidence_tier,
                "rationale": rationale
            },
            "raw_landmarks": pts.tolist()
        }

