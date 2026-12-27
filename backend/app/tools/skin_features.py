import math
from typing import Dict, Any, List, Tuple
import cv2
import numpy as np


class SkinFeatureExtractor:
    """
    Extracts objective cosmetic and photometric indicators across segmented
    facial skin regions (shine, redness, texture irregularity, pigmentation spots,
    skin tone, and undertone).
    """

    @classmethod
    def extract_features(
        cls,
        img_bgr: np.ndarray,
        region_masks: Dict[str, np.ndarray]
    ) -> Dict[str, Any]:
        hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
        lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
        gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

        region_metrics = {}
        all_cheek_pixels_lab = []

        for region_name, mask in region_masks.items():
            pixel_count = int(np.sum(mask > 0))
            if pixel_count < 20:
                continue

            # 1. Visible Shine (Specular Reflection Index)
            # High intensity in V channel, moderate to low saturation in S channel
            v_channel = hsv[:, :, 2]
            s_channel = hsv[:, :, 1]
            shine_pixels = (v_channel > 210) & (s_channel < 75) & (mask > 0)
            shine_pct = float(np.sum(shine_pixels) / pixel_count * 100)

            # 2. Surface Redness / Erythema Proxy (CIELAB a* channel)
            # a* channel represents Green (-128) to Red (+127), in OpenCV scaled to 0-255 (128 = neutral)
            a_channel = lab[:, :, 1]
            region_a = a_channel[mask > 0]
            mean_a = float(np.mean(region_a))
            std_a = float(np.std(region_a))

            # 3. Texture Irregularity / Roughness (Gradient Magnitude Density)
            # High local gradient standard deviation corresponds to visible pores or uneven surface
            sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
            sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
            gradient_mag = np.sqrt(sobelx**2 + sobely**2)
            region_grad = gradient_mag[mask > 0]
            mean_gradient = float(np.mean(region_grad))
            texture_std = float(np.std(region_grad))

            # 4. Visible Dark Spots / Uneven Pigmentation
            # Measure local negative luminance deviations
            l_channel = lab[:, :, 0]
            region_l = l_channel[mask > 0]
            median_l = float(np.median(region_l))
            spot_pixels = (l_channel < (median_l - 18)) & (mask > 0)
            spot_pct = float(np.sum(spot_pixels) / pixel_count * 100)

            region_metrics[region_name] = {
                "pixel_count": pixel_count,
                "shine_percentage": round(shine_pct, 2),
                "mean_redness_index": round(mean_a, 2),
                "redness_variance": round(std_a, 2),
                "texture_roughness_score": round(mean_gradient, 2),
                "texture_variance": round(texture_std, 2),
                "dark_spot_percentage": round(spot_pct, 2)
            }

            if "cheek" in region_name:
                all_cheek_pixels_lab.append(lab[mask > 0])

        # 5. Tone & Undertone Estimation via Individual Typology Angle (ITA)
        # Using cheeks as standard baseline (least prone to forehead shine/shadow)
        if all_cheek_pixels_lab:
            cheeks_combined = np.concatenate(all_cheek_pixels_lab, axis=0)
        else:
            # Fallback to any available mask
            combined_mask = np.zeros(gray.shape, dtype=np.uint8)
            for m in region_masks.values():
                combined_mask = cv2.bitwise_or(combined_mask, m)
            cheeks_combined = lab[combined_mask > 0]

        if len(cheeks_combined) > 0:
            # OpenCV LAB: L is 0-255 (standard 0-100 is L * 100/255), b is 0-255 (standard -128 to 127 is b - 128)
            raw_L = np.median(cheeks_combined[:, 0])
            raw_a = np.median(cheeks_combined[:, 1])
            raw_b = np.median(cheeks_combined[:, 2])

            standard_L = raw_L * (100.0 / 255.0)
            standard_a = raw_a - 128.0
            standard_b = raw_b - 128.0

            # ITA formula: arctan((L - 50) / b) * 180 / pi
            denom = max(0.1, float(standard_b))
            ita_rad = math.atan2(float(standard_L - 50.0), denom)
            ita_deg = math.degrees(ita_rad)

            # Cosmetic Skin Tone Classification based on ITA
            if ita_deg > 55.0:
                tone = "fair"
            elif ita_deg > 41.0:
                tone = "light"
            elif ita_deg > 28.0:
                tone = "medium"
            elif ita_deg > 10.0:
                tone = "tan"
            else:
                tone = "deep"

            # Undertone from b* (yellow-blue) and a* (red-green)
            b_a_diff = standard_b - standard_a
            if b_a_diff > 3.0:
                undertone = "warm"
            elif standard_a > standard_b + 1.0:
                undertone = "cool"
            else:
                undertone = "neutral"

            tone_summary = {
                "skin_tone_estimate": tone,
                "undertone_estimate": undertone,
                "ita_angle_degrees": round(ita_deg, 1),
                "luminance_l": round(standard_L, 1),
                "a_redness": round(standard_a, 1),
                "b_yellowness": round(standard_b, 1)
            }
        else:
            tone_summary = {
                "skin_tone_estimate": "medium",
                "undertone_estimate": "neutral",
                "ita_angle_degrees": 30.0,
                "luminance_l": 55.0,
                "a_redness": 10.0,
                "b_yellowness": 15.0
            }

        return {
            "regions": region_metrics,
            "tone_analysis": tone_summary
        }

