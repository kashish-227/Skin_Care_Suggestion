from typing import Dict, Any, List
from app.agents.state import SkinMatchState
from app.core.logging import logger


class RoutineAgent:
    @staticmethod
    async def generate(state: SkinMatchState) -> Dict[str, Any]:
        profile = state.get("user_profile") or {}
        user_products = state.get("user_products") or []
        skin_type = (profile.get("skin_type") or "combination").lower()
        concerns = profile.get("concerns") or []

        # Map user's existing products by category to avoid unnecessary duplication
        existing_by_cat = {}
        for p in user_products:
            if p.get("status") == "active":
                existing_by_cat[p["category"].lower()] = p

        # Morning Routine
        morning_steps = []
        
        # Step 1: Cleanser
        existing_cleanser = existing_by_cat.get("cleanser")
        morning_steps.append({
            "step_number": 1,
            "step_name": "Step 1: Gentle Morning Cleanse",
            "product_type": "Cleanser",
            "recommended_product_name": existing_cleanser["product_name"] if existing_cleanser else "CeraVe Hydrating Facial Cleanser",
            "brand": existing_cleanser["brand"] if existing_cleanser else "CeraVe",
            "frequency": "Daily AM" if skin_type in ["oily", "combination"] else "Rinse with lukewarm water or gentle cleanse",
            "purpose": "Removes overnight surface oil, sweat, and residual nighttime products without stripping lipids.",
            "how_to_apply": "Gently massage 1 pump onto damp face with fingertips for 30 seconds. Rinse thoroughly with lukewarm water."
        })

        # Step 2: Treatment / Serum (Optional depending on concerns)
        existing_serum = existing_by_cat.get("serum")
        if "dryness" in concerns:
            morning_steps.append({
                "step_number": 2,
                "step_name": "Step 2: Hydrating Serum",
                "product_type": "Serum",
                "recommended_product_name": existing_serum["product_name"] if existing_serum else "The Ordinary Hyaluronic Acid 2% + B5",
                "brand": existing_serum["brand"] if existing_serum else "The Ordinary",
                "frequency": "Daily AM",
                "purpose": "Draws atmospheric moisture into the upper epidermal layers to plump and hydrate.",
                "how_to_apply": "Apply 3-4 drops to slightly damp skin and pat gently until absorbed."
            })
        elif "visible shine" in concerns or "blemish-like area" in concerns:
            morning_steps.append({
                "step_number": 2,
                "step_name": "Step 2: Balancing Serum",
                "product_type": "Serum",
                "recommended_product_name": existing_serum["product_name"] if existing_serum else "The Ordinary Niacinamide 10% + Zinc 1%",
                "brand": existing_serum["brand"] if existing_serum else "The Ordinary",
                "frequency": "Daily AM",
                "purpose": "Supports sebum regulation and refines visible skin texture.",
                "how_to_apply": "Smooth a small drop evenly over entire face before heavier creams."
            })

        # Step 3: Moisturiser
        existing_moisturizer = existing_by_cat.get("moisturizer")
        morning_steps.append({
            "step_number": len(morning_steps) + 1,
            "step_name": f"Step {len(morning_steps) + 1}: Lightweight Hydration",
            "product_type": "Moisturizer",
            "recommended_product_name": existing_moisturizer["product_name"] if existing_moisturizer else "Neutrogena Hydro Boost Water Gel",
            "brand": existing_moisturizer["brand"] if existing_moisturizer else "Neutrogena",
            "frequency": "Daily AM",
            "purpose": "Replenishes skin moisture barrier and prepares skin for sunscreen.",
            "how_to_apply": "Smooth a dime-sized amount over face and neck."
        })

        # Step 4: Sunscreen (Mandatory AM)
        existing_sunscreen = existing_by_cat.get("sunscreen")
        morning_steps.append({
            "step_number": len(morning_steps) + 1,
            "step_name": f"Step {len(morning_steps) + 1}: Broad Spectrum Sun Protection",
            "product_type": "Sunscreen",
            "recommended_product_name": existing_sunscreen["product_name"] if existing_sunscreen else "La Roche-Posay Anthelios Melt-in Milk SPF 60",
            "brand": existing_sunscreen["brand"] if existing_sunscreen else "La Roche-Posay",
            "frequency": "Daily AM (reapply every 2 hours if exposed to direct sun)",
            "purpose": "Protects against UVA/UVB photoaging, hyperpigmentation, and cellular damage.",
            "how_to_apply": "Apply two full finger-lengths generously to face, ears, and neck as the final morning step."
        })

        # Evening Routine
        evening_steps = []
        evening_steps.append({
            "step_number": 1,
            "step_name": "Step 1: Evening Cleanser",
            "product_type": "Cleanser",
            "recommended_product_name": existing_cleanser["product_name"] if existing_cleanser else "La Roche-Posay Toleriane Hydrating Cleanser",
            "brand": existing_cleanser["brand"] if existing_cleanser else "La Roche-Posay",
            "frequency": "Daily PM",
            "purpose": "Effectively breaks down daytime sunscreen, environmental pollutants, and excess sebum.",
            "how_to_apply": "Massage gently on damp skin for 45-60 seconds. Rinse with lukewarm water and pat dry with clean towel."
        })

        evening_steps.append({
            "step_number": 2,
            "step_name": "Step 2: Barrier Repair Moisturizer",
            "product_type": "Moisturizer",
            "recommended_product_name": existing_moisturizer["product_name"] if existing_moisturizer else "CeraVe PM Facial Moisturizing Lotion",
            "brand": existing_moisturizer["brand"] if existing_moisturizer else "CeraVe",
            "frequency": "Daily PM",
            "purpose": "Delivers ceramides, niacinamide, and fatty acids to restore the stratum corneum during overnight renewal.",
            "how_to_apply": "Apply 1-2 pumps across face and neck."
        })

        guidance = (
            "Introduction Guidance: When adding any new skincare product, introduce only one product at a time. "
            "Perform a 24-hour patch test on your inner arm or jawline to observe personal tolerance."
        )

        routine_payload = {
            "routine_name": "Personalized Balanced Routine",
            "morning_steps": morning_steps,
            "evening_steps": evening_steps,
            "guidance_notes": guidance
        }

        return {
            "generated_routine": routine_payload,
            "completed_steps": ["routine_generation_completed"]
        }

