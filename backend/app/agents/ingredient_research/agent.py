from typing import Dict, Any, List
from app.agents.state import SkinMatchState
from app.tools.wikipedia import search_ingredient_info
from app.core.logging import logger


class IngredientResearchAgent:
    @staticmethod
    async def investigate(state: SkinMatchState) -> Dict[str, Any]:
        discovered = state.get("discovered_products") or []
        findings = []

        # Collect unique active ingredients from candidate products
        ingredients_to_check = set()
        for prod in discovered:
            raw_data = prod.get("ingredient_data") or {}
            key_actives = raw_data.get("key_actives") or []
            for act in key_actives:
                clean_name = act.split("(")[0].strip()
                if clean_name:
                    ingredients_to_check.add(clean_name)

        # Fallback common actives if none listed in raw product
        if not ingredients_to_check:
            ingredients_to_check = {"Ceramides", "Hyaluronic Acid", "Niacinamide"}

        for ing in ingredients_to_check:
            info = await search_ingredient_info(ing)
            findings.append({
                "ingredient": ing,
                "title": info.get("title", ing),
                "function": info.get("summary", ""),
                "category": info.get("category", "Active"),
                "potential_sensitivities": info.get("potential_sensitivities", ""),
                "source": info.get("source", "")
            })

        return {
            "ingredient_research": findings,
            "completed_steps": ["ingredient_research_completed"]
        }

