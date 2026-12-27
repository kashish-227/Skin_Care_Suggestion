from typing import Dict, Any, List
from app.agents.state import SkinMatchState
from app.core.logging import logger


class ProductComparisonAgent:
    @staticmethod
    async def compare(state: SkinMatchState) -> Dict[str, Any]:
        discovered = state.get("discovered_products") or []
        safety_results = state.get("safety_results") or []
        profile = state.get("user_profile") or {}
        concerns = profile.get("concerns") or []
        budget = profile.get("budget") or "$$"

        safety_map = {
            f"{s['brand']}_{s['product_name']}": s for s in safety_results
        }

        final_recommendations = []
        for prod in discovered:
            key = f"{prod.get('brand')}_{prod.get('product_name')}"
            safety = safety_map.get(key, {"is_safe": True, "sensitivity_flags": [], "interaction_warnings": []})

            # Formulate explicit qualitative pros and cautions
            pros = []
            cautions = list(safety.get("sensitivity_flags", [])) + list(safety.get("interaction_warnings", []))
            
            raw_ing = prod.get("ingredient_data") or {}
            if raw_ing.get("fragrance_free"):
                pros.append("Fragrance-free formulation suitable for sensitive complexions.")
            if raw_ing.get("comedogenic_rating") == "non-comedogenic":
                pros.append("Non-comedogenic (unlikely to clog pores).")
            if raw_ing.get("oil_free"):
                pros.append("Oil-free texture suitable for shine-prone areas.")

            actives = raw_ing.get("key_actives") or []
            if actives:
                pros.append(f"Contains targeted ingredients: {', '.join(actives[:3])}.")

            # Derive suitability explanation grounded in user concerns
            matched_concerns = [c for c in concerns if any(c.lower() in act.lower() or c.lower() in prod.get("description", "").lower() for act in actives)]
            if matched_concerns:
                reason = f"Selected because it addresses your recorded concerns ({', '.join(matched_concerns)}) while matching your preference profile."
                suitability = "Strong Match"
            else:
                reason = f"Recommended as a gentle, barrier-friendly option in the {prod.get('category')} category."
                suitability = "Good Match"

            if not safety.get("is_safe"):
                suitability = "Caution Advised"

            final_recommendations.append({
                "product": prod,
                "recommendation_reason": reason,
                "pros": pros,
                "cautions": cautions,
                "suitability_match": suitability
            })

        # Rank safe items first
        final_recommendations.sort(key=lambda x: 0 if x["suitability_match"] != "Caution Advised" else 1)

        return {
            "comparison_results": final_recommendations,
            "final_recommendations": final_recommendations,
            "completed_steps": ["product_comparison_completed"]
        }

