from datetime import date, timedelta
from typing import Dict, Any, List
from app.agents.state import SkinMatchState
from app.core.logging import logger


class ReportingAgent:
    @staticmethod
    async def generate_report(state: SkinMatchState, report_type: str = "weekly") -> Dict[str, Any]:
        skin_history = state.get("skin_history") or []
        user_products = state.get("user_products") or []
        user_profile = state.get("user_profile") or {}

        today = date.today()
        days_back = 7 if report_type == "weekly" else 30
        period_start = today - timedelta(days=days_back)

        # Build chart-ready trend datapoints
        chart_data = []
        for i, h in enumerate(reversed(skin_history[:days_back])):
            obs = h.get("user_observations", {})
            chart_data.append({
                "day": h.get("log_date", f"Day {i+1}"),
                "dryness": obs.get("dryness", 2),
                "oiliness": obs.get("oiliness", 2),
                "redness": obs.get("redness", 1),
                "breakouts": obs.get("breakouts", 0)
            })

        report_payload = {
            "title": f"SkinMatch AI {report_type.capitalize()} Skincare Progress Report",
            "period": f"{period_start.isoformat()} to {today.isoformat()}",
            "days_tracked": len(skin_history),
            "profile_summary": {
                "skin_type": user_profile.get("skin_type", "Not specified"),
                "concerns": user_profile.get("concerns", [])
            },
            "active_products_count": len([p for p in user_products if p.get("status") == "active"]),
            "chart_data": chart_data,
            "observations_summary": (
                f"You recorded {len(skin_history)} tracking sessions in this period. "
                "Observations indicate steady daily consistency. Continue monitoring barrier comfort."
            ),
            "disclaimer": "This report summarizes cosmetic self-reported and vision observations. It does not replace medical consultation."
        }

        return {
            "report_result": report_payload,
            "completed_steps": [f"{report_type}_report_completed"]
        }

