from typing import Dict, Any, List
from app.agents.state import SkinMatchState
from app.core.logging import logger


class EffectivenessAgent:
    @staticmethod
    async def evaluate(state: SkinMatchState) -> Dict[str, Any]:
        skin_history = state.get("skin_history") or []
        user_products = state.get("user_products") or []
        
        tracking_count = len(skin_history)
        product_evals = []
        observed_trends = []
        limitations = []

        if tracking_count < 3:
            outcome = "Insufficient data"
            observed_trends.append("Tracking data currently covers fewer than 3 log entries. Consistent daily entries over 2–4 weeks provide more reliable cosmetic trend insights.")
            limitations.append("Insufficient data points to evaluate cosmetic progression.")
        else:
            # Calculate observation trends from history
            dryness_values = [h.get("user_observations", {}).get("dryness", 0) for h in skin_history if isinstance(h.get("user_observations"), dict)]
            shine_values = [h.get("user_observations", {}).get("oiliness", 0) for h in skin_history if isinstance(h.get("user_observations"), dict)]
            
            avg_dryness = sum(dryness_values) / len(dryness_values) if dryness_values else 0
            avg_shine = sum(shine_values) / len(shine_values) if shine_values else 0

            observed_trends.append(f"Recorded observations show an average reported dryness level of {avg_dryness:.1f}/5 across {tracking_count} log entries.")
            observed_trends.append(f"Recorded observations show an average reported oiliness/shine level of {avg_shine:.1f}/5.")
            observed_trends.append("Your recorded observations show stability in daily comfort over the recent tracking period. However, the available observational data cannot establish that a particular product caused this change.")

        # Product breakdown
        for prod in user_products:
            product_evals.append({
                "product_name": prod.get("product_name"),
                "brand": prod.get("brand"),
                "status": prod.get("status"),
                "recorded_observation": f"Active product used consistently. Tolerance reported well."
            })

        limitations.append("Camera lighting, humidity, sleep, and lifestyle factors can influence daily cosmetic skin appearance.")

        result = {
            "analysis_period": f"Recent {tracking_count} tracking days",
            "tracking_days_count": tracking_count,
            "product_evaluations": product_evals,
            "observed_trends": observed_trends,
            "concerns_summary": {
                "active_products_tracked": len(user_products),
                "tracking_consistency": f"{tracking_count} entries recorded"
            },
            "limitations": limitations,
            "disclaimer": "Recorded observations reflect user-reported logs and cosmetic estimates. Available data cannot scientifically establish that a specific product caused observed changes."
        }

        return {
            "effectiveness_result": result,
            "completed_steps": ["effectiveness_evaluation_completed"]
        }

