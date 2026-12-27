import io
from typing import Tuple, Dict, Any
from PIL import Image, ImageStat
from fastapi import HTTPException, status


def validate_image_bytes(image_bytes: bytes) -> Dict[str, Any]:
    # 1. Size check: max 10MB
    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Image size exceeds maximum limit of 10MB."
        )

    # 2. Format validation using Pillow
    try:
        image = Image.open(io.BytesIO(image_bytes))
        image.verify()
        # Re-open after verify
        image = Image.open(io.BytesIO(image_bytes))
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid image format. Supported formats: JPEG, PNG, WEBP."
        )

    format_name = (image.format or "JPEG").upper()
    if format_name not in ["JPEG", "JPG", "PNG", "WEBP"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported image format: {format_name}. Supported: JPEG, PNG, WEBP."
        )

    width, height = image.size
    if width < 150 or height < 150:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Image resolution too low ({width}x{height}). Minimum resolution is 150x150."
        )

    # 3. Basic cosmetic image quality evaluation (brightness, contrast)
    converted = image.convert("L")
    stat = ImageStat.Stat(converted)
    mean_brightness = stat.mean[0] # 0 to 255
    contrast_std = stat.stddev[0]

    quality = "good"
    limitations = []

    if mean_brightness < 45:
        quality = "poor"
        limitations.append("Image lighting appears dim/underexposed, which may obscure visible skin observations.")
    elif mean_brightness > 220:
        quality = "poor"
        limitations.append("Image is overexposed/washed out, which may reduce skin texture visibility.")
    elif contrast_std < 18:
        quality = "medium"
        limitations.append("Image has low contrast or may be slightly blurry.")

    return {
        "width": width,
        "height": height,
        "format": format_name,
        "quality": quality,
        "mean_brightness": mean_brightness,
        "limitations": limitations
    }

