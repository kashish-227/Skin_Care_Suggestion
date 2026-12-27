from typing import Dict, Any, List, Tuple, Optional
import cv2
import numpy as np


class SkinRegionSegmenter:
    """
    Extracts isolated skin regions (Forehead, Nose, Left Cheek, Right Cheek,
    Chin, Under-Eye) using landmark-bounded polygons combined with YCrCb/HSV
    skin-color filtering to exclude eyes, eyebrows, lips, hair, and beard.
    """

    # Polygon landmark indices
    FOREHEAD_LANDMARKS = [10, 67, 109, 103, 54, 21, 68, 104, 108, 151, 337, 333, 284, 251, 389, 356, 332, 297]
    NOSE_LANDMARKS = [168, 6, 197, 195, 5, 4, 1, 19, 94, 2, 98, 97, 326, 327]
    LEFT_CHEEK_LANDMARKS = [116, 123, 147, 213, 192, 214, 210, 211, 32, 208, 171, 140, 176, 148, 152, 377, 400]
    # Right cheek mirror
    RIGHT_CHEEK_LANDMARKS = [345, 352, 376, 433, 416, 434, 430, 431, 262, 428, 396, 369, 400, 377, 152]
    CHIN_LANDMARKS = [175, 199, 200, 18, 420, 399, 152, 377, 400, 378, 379, 365, 397, 288, 361, 323, 454]
    LEFT_UNDER_EYE_LANDMARKS = [111, 117, 118, 119, 120, 100, 126, 209, 49, 131, 134, 230]
    RIGHT_UNDER_EYE_LANDMARKS = [340, 346, 347, 348, 349, 329, 355, 429, 279, 360, 363, 450]

    # Non-skin exclusion polygons
    LEFT_EYE = [33, 160, 158, 133, 153, 144, 33]
    RIGHT_EYE = [263, 387, 385, 362, 380, 373, 263]
    LEFT_EYEBROW = [70, 63, 105, 66, 107, 55, 65, 52, 53, 46, 70]
    RIGHT_EYEBROW = [336, 296, 334, 293, 300, 285, 295, 282, 283, 276, 336]
    LIPS_OUTER = [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291, 375, 321, 405, 314, 17, 84, 181, 91, 146, 61]

    @classmethod
    def create_region_masks(
        cls, 
        img_bgr: np.ndarray, 
        landmarks: List[List[float]]
    ) -> Dict[str, np.ndarray]:
        h, w, _ = img_bgr.shape
        pts = np.array(landmarks)

        # 1. Base skin color detection via YCrCb color space
        ycrcb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2YCrCb)
        # Standard physiological skin chrominance bounds
        skin_mask = cv2.inRange(ycrcb, np.array([0, 133, 77]), np.array([255, 173, 127]))
        # Clean morphological noise
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        skin_mask = cv2.morphologyEx(skin_mask, cv2.MORPH_OPEN, kernel, iterations=1)

        # 2. Polygon helper
        def get_poly_mask(idx_list: List[int]) -> np.ndarray:
            poly_pts = pts[idx_list][:, :2].astype(np.int32)
            mask = np.zeros((h, w), dtype=np.uint8)
            cv2.fillConvexPoly(mask, poly_pts, 255)
            return mask

        # Exclusions mask (eyes, brows, lips)
        exclusions = np.zeros((h, w), dtype=np.uint8)
        for excl in [cls.LEFT_EYE, cls.RIGHT_EYE, cls.LEFT_EYEBROW, cls.RIGHT_EYEBROW, cls.LIPS_OUTER]:
            ex_pts = pts[excl][:, :2].astype(np.int32)
            cv2.fillPoly(exclusions, [ex_pts], 255)

        # Build region masks
        regions = {
            "forehead": get_poly_mask(cls.FOREHEAD_LANDMARKS),
            "nose": get_poly_mask(cls.NOSE_LANDMARKS),
            "left_cheek": get_poly_mask(cls.LEFT_CHEEK_LANDMARKS),
            "right_cheek": get_poly_mask(cls.RIGHT_CHEEK_LANDMARKS),
            "chin": get_poly_mask(cls.CHIN_LANDMARKS),
            "left_under_eye": get_poly_mask(cls.LEFT_UNDER_EYE_LANDMARKS),
            "right_under_eye": get_poly_mask(cls.RIGHT_UNDER_EYE_LANDMARKS),
        }

        # Combine under-eye regions into single mask
        regions["under_eye"] = cv2.bitwise_or(regions.pop("left_under_eye"), regions.pop("right_under_eye"))

        # Refine each region mask: must be within polygon, excluded from eyes/mouth, and matching skin color
        refined_masks = {}
        for r_name, r_mask in regions.items():
            # Remove eye/lip exclusions
            valid_geom = cv2.bitwise_and(r_mask, cv2.bitwise_not(exclusions))
            # Keep pixels that meet skin threshold (or fallback to geometry if strict skin color fails)
            combined = cv2.bitwise_and(valid_geom, skin_mask)
            if np.sum(combined > 0) < 50:
                # Fallback to pure geometric mask if skin color filter was over-restrictive (e.g. non-standard white balance)
                combined = valid_geom
            refined_masks[r_name] = combined

        return refined_masks

