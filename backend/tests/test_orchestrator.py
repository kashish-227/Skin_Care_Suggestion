import io
import pytest
from PIL import Image
from app.agents.orchestrator import skinmatch_orchestrator


@pytest.mark.asyncio
async def test_skin_analysis_orchestrator():
    img = Image.new("RGB", (300, 300), color=(200, 160, 140))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")

    initial_state = {
        "request_id": "req-test-1",
        "user_id": "11111111-2222-3333-4444-555555555555",
        "request_type": "skin_analysis",
        "image_bytes": buf.getvalue(),
        "user_profile": {
            "skin_type": "combination",
            "concerns": ["visible shine", "dryness"],
            "sensitivities": []
        },
        "errors": [],
        "completed_steps": []
    }

    result = await skinmatch_orchestrator.ainvoke(initial_state)
    assert "analysis_output" in result
    assert result["analysis_output"]["apparent_skin_type"] == "combination"
    assert "skin_analysis_completed" in result["completed_steps"]


@pytest.mark.asyncio
async def test_product_research_pipeline_orchestrator():
    initial_state = {
        "request_id": "req-test-2",
        "user_id": "11111111-2222-3333-4444-555555555555",
        "request_type": "product_research",
        "research_query": {
            "category": "cleanser"
        },
        "user_profile": {
            "skin_type": "dry",
            "sensitivities": ["fragrance"]
        },
        "errors": [],
        "completed_steps": []
    }

    result = await skinmatch_orchestrator.ainvoke(initial_state)
    assert "discovered_products" in result
    assert len(result["discovered_products"]) > 0
    assert "ingredient_research" in result
    assert "safety_results" in result
    assert "comparison_results" in result
    assert "product_comparison_completed" in result["completed_steps"]


@pytest.mark.asyncio
async def test_routine_orchestrator():
    initial_state = {
        "request_id": "req-test-3",
        "user_id": "11111111-2222-3333-4444-555555555555",
        "request_type": "routine_generation",
        "user_profile": {
            "skin_type": "oily",
            "concerns": ["visible shine"]
        },
        "errors": [],
        "completed_steps": []
    }

    result = await skinmatch_orchestrator.ainvoke(initial_state)
    assert "generated_routine" in result
    routine = result["generated_routine"]
    assert len(routine["morning_steps"]) > 0
    assert len(routine["evening_steps"]) > 0


@pytest.mark.asyncio
async def test_chatbot_orchestrator():
    initial_state = {
        "request_id": "req-test-4",
        "user_id": "11111111-2222-3333-4444-555555555555",
        "request_type": "chatbot",
        "chatbot_question": "What is in my morning routine?",
        "user_profile": {
            "skin_type": "combination",
            "concerns": ["dryness"]
        },
        "current_routine": {
            "morning_steps": [{"step_number": 1, "product_type": "Cleanser"}],
            "evening_steps": [{"step_number": 1, "product_type": "Moisturizer"}]
        },
        "errors": [],
        "completed_steps": []
    }

    result = await skinmatch_orchestrator.ainvoke(initial_state)
    assert "chatbot_response" in result
    assert len(result["chatbot_response"]) > 0
