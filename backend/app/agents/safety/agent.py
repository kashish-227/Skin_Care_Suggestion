from typing import Dict, Any, List
from app.agents.state import SkinMatchState
from app.agents.safety.rules import check_user_sensitivities, check_ingredient_interactions
from app.core.logging import logger


class SafetyAgent:
    @staticmethod
    async def review(state: SkinMatchState) -> Dict[str, Any]:
        profile = state.get("user_profile") or {}
        user_sensitivities = profile.get("sensitivities") or []
        discovered = state.get("discovered_products") or []
        safety_results = []

        for prod in discovered:
            raw_data = prod.get("ingredient_data") or {}
            key_actives = raw_data.get("key_actives") or []
            
            # 1. Deterministic Sensitivity Check
            sensitivity_flags = check_user_sensitivities(key_actives, user_sensitivities)
            
            # Check fragrance flag if user is sensitive to fragrance
            if any("fragrance" in s.lower() for s in user_sensitivities):
                if raw_data.get("fragrance_free") is False:
                    sensitivity_flags.append("Product is not labeled fragrance-free.")

            # 2. Ingredient interaction check
            interaction_warnings = check_ingredient_interactions(key_actives)

            is_safe = len(sensitivity_flags) == 0
            safety_results.append({
                "product_name": prod.get("product_name"),
                "brand": prod.get("brand"),
                "is_safe": is_safe,
                "sensitivity_flags": sensitivity_flags,
                "interaction_warnings": interaction_warnings,
                "safety_clearance": "approved" if is_safe else "caution_advised"
            })

        return {
            "safety_results": safety_results,
            "completed_steps": ["safety_review_completed"]
        }

