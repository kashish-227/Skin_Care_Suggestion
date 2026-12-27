import sys
import asyncio
import os
# Ensure project root is on PYTHONPATH
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(project_root)

from app.agents.orchestrator import skinmatch_orchestrator

async def main():
    initial_state = {
        "request_id": "req-demo-1",
        "user_id": "11111111-2222-3333-4444-555555555555",
        "request_type": "product_research",
        "research_query": {"category": "cleanser"},
        "user_profile": {"skin_type": "dry", "sensitivities": ["fragrance"]},
        "errors": [],
        "completed_steps": []
    }
    result = await skinmatch_orchestrator.ainvoke(initial_state)
    print("=== Orchestrator Result Keys ===")
    print(list(result.keys()))
    print("Discovered products:", len(result.get('discovered_products', [])))
    print("Ingredient research items:", len(result.get('ingredient_research', [])))
    print("Safety results:", len(result.get('safety_results', [])))
    print("Comparison results:", len(result.get('comparison_results', [])))
    print("Completed steps:", result.get('completed_steps'))

if __name__ == "__main__":
    asyncio.run(main())

