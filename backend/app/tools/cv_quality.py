import cv2
import numpy as np
from typing import Dict, Any, List, Tuple


class ImageQualityAssessor:
    """
    Evaluates image resolution, blur, lighting, exposure, and color saturation
    before passing images to computer vision and AI vision pipelines.
    """

    MIN_WIDTH = 250
    MIN_HEIGHT = 250
    BLUR_THRESHOLD_SEVERE = 45.0
    BLUR_THRESHOLD_MODERATE = 85.0
    UNDEREXPOSURE_MEAN = 50.0
    OVEREXPOSURE_MEAN = 215.0

    @classmethod
    def assess_quality(cls, image_bytes: bytes) -> Dict[str, Any]:
        # Decode image using OpenCV
        np_arr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

        if img is None:
            return {
                "is_valid": False,
                "quality_tier": "unusable",
                "warnings": ["The provided file could not be decoded as a valid image."],
                "actionable_guidance": ["Upload a clear JPEG, PNG, or WEBP photograph."],
                "metrics": {}
            }

        height, width, _ = img.shape
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        warnings: List[str] = []
        guidance: List[str] = []

        # 1. Resolution Check
        if width < cls.MIN_WIDTH or height < cls.MIN_HEIGHT:
            warnings.append(f"Image resolution is too low ({width}x{height}px). Minimum required is {cls.MIN_WIDTH}x{cls.MIN_HEIGHT}px.")
            guidance.append("Please upload a higher-resolution photograph taken closer to the face.")

        # 2. Blur / Sharpness Check (Laplacian Variance)
        laplacian_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        is_blurry = False
        if laplacian_var < cls.BLUR_THRESHOLD_SEVERE:
            is_blurry = True
            warnings.append(f"Severe camera blur detected (sharpness score: {laplacian_var:.1f}).")
            guidance.append("Hold your camera steady or rest your arms against a surface while taking the photo.")
        elif laplacian_var < cls.BLUR_THRESHOLD_MODERATE:
            is_blurry = True
            warnings.append(f"Moderate image softness detected (sharpness score: {laplacian_var:.1f}). Fine skin texture may be obscured.")
            guidance.append("Ensure the camera autofocuses on your face before snapping.")

        # 3. Lighting & Exposure Check
        mean_brightness = float(np.mean(gray))
        std_contrast = float(np.std(gray))

        # Check shadow/highlight clipping
        shadow_clipping_pct = float(np.sum(gray < 15) / gray.size * 100)
        highlight_clipping_pct = float(np.sum(gray > 240) / gray.size * 100)

        exposure_status = "normal"
        if mean_brightness < cls.UNDEREXPOSURE_MEAN or shadow_clipping_pct > 25.0:
            exposure_status = "underexposed"
            warnings.append("Photograph is underexposed or in dim lighting; subtle skin tone and surface textures cannot be measured reliably.")
            guidance.append("Face toward a window or a diffused warm/neutral lamp.")
        elif mean_brightness > cls.OVEREXPOSURE_MEAN or highlight_clipping_pct > 20.0:
            exposure_status = "overexposed"
            warnings.append("Photograph has harsh flash or overexposed highlights washing out skin surface details.")
            guidance.append("Turn off camera flash and avoid direct sunlight casting severe glare.")

        if std_contrast < 22.0:
            warnings.append("Low tonal dynamic range detected; image lacks natural skin surface contrast.")

        # 4. Filter / Unnatural Saturation Check
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        mean_saturation = float(np.mean(hsv[:, :, 1]))
        if mean_saturation > 165.0:
            warnings.append("High artificial color saturation detected; photograph may contain a beauty filter or post-processing tint.")
            guidance.append("Use an original, unfiltered camera photo without social media filters.")

        # Determine overall quality tier
        if width < cls.MIN_WIDTH or height < cls.MIN_HEIGHT or laplacian_var < cls.BLUR_THRESHOLD_SEVERE or shadow_clipping_pct > 40.0:
            quality_tier = "poor"
            is_valid = False
        elif is_blurry or exposure_status != "normal" or std_contrast < 22.0:
            quality_tier = "medium"
            is_valid = True
        else:
            quality_tier = "good"
            is_valid = True

        return {
            "is_valid": is_valid,
            "quality_tier": quality_tier,
            "warnings": warnings,
            "actionable_guidance": guidance,
            "metrics": {
                "width": width,
                "height": height,
                "blur_score": round(laplacian_var, 2),
                "is_blurry": is_blurry,
                "mean_brightness": round(mean_brightness, 2),
                "std_contrast": round(std_contrast, 2),
                "exposure_status": exposure_status,
                "shadow_clipping_pct": round(shadow_clipping_pct, 2),
                "highlight_clipping_pct": round(highlight_clipping_pct, 2),
                "mean_saturation": round(mean_saturation, 2)
            }
        }

