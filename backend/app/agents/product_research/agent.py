from typing import Dict, Any, List
from app.agents.state import SkinMatchState
from app.tools.web_search import search_skincare_products
from app.core.logging import logger


class ProductResearchAgent:
    @staticmethod
    async def research(state: SkinMatchState) -> Dict[str, Any]:
        query = state.get("research_query") or {}
        category = query.get("category") or "cleanser"
        skincare_goal = query.get("skincare_goal") or ""
        profile = state.get("user_profile") or {}
        budget = profile.get("budget")

        logger.info(f"ProductResearchAgent executing discovery for category={category}, budget={budget}")
        candidates = await search_skincare_products(
            category=category,
            query_terms=skincare_goal,
            budget=budget
        )

        return {
            "discovered_products": candidates,
            "completed_steps": ["product_research_completed"]
        }

