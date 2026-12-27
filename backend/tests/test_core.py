import pytest
from app.core.security import get_password_hash, verify_password, create_access_token, decode_access_token
from app.agents.safety.rules import check_user_sensitivities, check_ingredient_interactions
from app.tools.image_validation import validate_image_bytes
import io
from PIL import Image, ImageDraw


def test_password_hashing():
    password = "SecretPassword123!"
    hashed = get_password_hash(password)
    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("WrongPassword", hashed) is False


def test_jwt_token_flow():
    user_id = "11111111-2222-3333-4444-555555555555"
    token = create_access_token(user_id)
    payload = decode_access_token(token)
    assert payload is not None
    assert payload.get("sub") == user_id


def test_safety_rules():
    # Sensitivities check
    actives = ["Niacinamide 10%", "Zinc PCA 1%"]
    sensitivities = ["niacinamide"]
    flags = check_user_sensitivities(actives, sensitivities)
    assert len(flags) > 0
    assert "niacinamide" in flags[0].lower()

    # Interaction warning check (Salicylic Acid + Retinol)
    combined_actives = ["Salicylic Acid 2%", "Retinol 0.5%"]
    warnings = check_ingredient_interactions(combined_actives)
    assert len(warnings) > 0


def test_image_validation_valid():
    img = Image.new("RGB", (300, 300), color=(200, 160, 140))
    draw = ImageDraw.Draw(img)
    draw.rectangle([50, 50, 250, 250], fill=(120, 80, 60))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    res = validate_image_bytes(buf.getvalue())
    assert res["quality"] == "good"
    assert res["width"] == 300
    assert res["height"] == 300
