from typing import Dict, Any, List
from app.agents.state import SkinMatchState
from app.core.logging import logger


class DailyTrackingAgent:
    @staticmethod
    async def process_log(state: SkinMatchState) -> Dict[str, Any]:
        submission = state.get("daily_tracking_input") or {}
        user_observations = submission.get("user_observations") or {}
        skin_history = state.get("skin_history") or []
        baseline_analysis = state.get("skin_analysis") or {}

        # Synthesize daily observation metrics
        dryness_score = user_observations.get("dryness", 2)
        oiliness_score = user_observations.get("oiliness", 2)
        redness_score = user_observations.get("redness", 1)
        notes = user_observations.get("notes", "")

        # Compare with baseline observations if present
        baseline_obs = baseline_analysis.get("analysis", {}).get("observations", [])
        comparison_notes = []
        if baseline_obs:
            comparison_notes.append(f"Comparison against baseline: Initial consultation noted {len(baseline_obs)} cosmetic observations.")

        result = {
            "daily_summary": {
                "dryness_level": dryness_score,
                "oiliness_level": oiliness_score,
                "redness_level": redness_score,
                "notes": notes,
                "comparison_notes": comparison_notes,
                "history_length": len(skin_history) + 1
            }
        }

        return {
            "daily_tracking_result": result,
            "completed_steps": ["daily_tracking_completed"]
        }

