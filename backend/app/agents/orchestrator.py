from typing import Dict, Any, Literal, Optional
from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph, START, END
from app.agents.state import SkinMatchState
from app.agents.profile.context_agent import ProfileContextAgent
from app.agents.skin_analysis.agent import SkinAnalysisAgent
from app.agents.product_research.agent import ProductResearchAgent
from app.agents.ingredient_research.agent import IngredientResearchAgent
from app.agents.safety.agent import SafetyAgent
from app.agents.comparison.agent import ProductComparisonAgent
from app.agents.routine.agent import RoutineAgent
from app.agents.daily_tracking.agent import DailyTrackingAgent
from app.agents.effectiveness.agent import EffectivenessAgent
from app.agents.reporting.agent import ReportingAgent
from app.agents.chatbot.agent import ChatbotAgent
from app.core.logging import logger
from sqlalchemy.ext.asyncio import AsyncSession


# Node Wrappers
async def load_context_node(state: SkinMatchState, config: Optional[RunnableConfig] = None) -> Dict[str, Any]:
    db: AsyncSession = (config or {}).get("configurable", {}).get("db")
    if not db:
        logger.warning("No database session passed in configurable, skipping persistent context loading")
        return {"completed_steps": ["context_skipped_no_db"]}
    return await ProfileContextAgent.load_context(state, db)


async def skin_analysis_node(state: SkinMatchState) -> Dict[str, Any]:
    return await SkinAnalysisAgent.analyze(state)


async def product_research_node(state: SkinMatchState) -> Dict[str, Any]:
    return await ProductResearchAgent.research(state)


async def ingredient_research_node(state: SkinMatchState) -> Dict[str, Any]:
    return await IngredientResearchAgent.investigate(state)


async def safety_node(state: SkinMatchState) -> Dict[str, Any]:
    return await SafetyAgent.review(state)


async def comparison_node(state: SkinMatchState) -> Dict[str, Any]:
    return await ProductComparisonAgent.compare(state)


async def routine_node(state: SkinMatchState) -> Dict[str, Any]:
    return await RoutineAgent.generate(state)


async def daily_tracking_node(state: SkinMatchState) -> Dict[str, Any]:
    return await DailyTrackingAgent.process_log(state)


async def effectiveness_node(state: SkinMatchState) -> Dict[str, Any]:
    return await EffectivenessAgent.evaluate(state)


async def reporting_node(state: SkinMatchState) -> Dict[str, Any]:
    report_type = state.get("request_type") or "weekly"
    if "monthly" in report_type:
        return await ReportingAgent.generate_report(state, "monthly")
    return await ReportingAgent.generate_report(state, "weekly")


async def chatbot_node(state: SkinMatchState) -> Dict[str, Any]:
    return await ChatbotAgent.chat(state)


def route_request(state: SkinMatchState) -> Literal[
    "skin_analysis",
    "product_research",
    "routine",
    "daily_tracking",
    "effectiveness",
    "reporting",
    "chatbot",
    "end"
]:
    req_type = state.get("request_type", "")
    if req_type == "skin_analysis":
        return "skin_analysis"
    elif req_type == "product_research":
        return "product_research"
    elif req_type == "routine_generation":
        return "routine"
    elif req_type == "daily_tracking":
        return "daily_tracking"
    elif req_type == "effectiveness":
        return "effectiveness"
    elif req_type in ["report", "weekly_report", "monthly_report"]:
        return "reporting"
    elif req_type == "chatbot":
        return "chatbot"
    return "end"


def route_after_skin_analysis(state: SkinMatchState) -> Literal["product_research", "end"]:
    if state.get("generate_routine_after_analysis") or state.get("request_type") == "full_consultation":
        return "product_research"
    return "end"


def route_after_comparison(state: SkinMatchState) -> Literal["routine", "end"]:
    if state.get("generate_routine_after_analysis") or state.get("request_type") == "full_consultation":
        return "routine"
    return "end"


def build_orchestrator():
    builder = StateGraph(SkinMatchState)

    # Register Nodes
    builder.add_node("load_context", load_context_node)
    builder.add_node("skin_analysis", skin_analysis_node)
    builder.add_node("product_research", product_research_node)
    builder.add_node("ingredient_research", ingredient_research_node)
    builder.add_node("safety_review", safety_node)
    builder.add_node("comparison", comparison_node)
    builder.add_node("routine", routine_node)
    builder.add_node("daily_tracking", daily_tracking_node)
    builder.add_node("effectiveness", effectiveness_node)
    builder.add_node("reporting", reporting_node)
    builder.add_node("chatbot", chatbot_node)

    # Edge from START to context loading
    builder.add_edge(START, "load_context")

    # Conditional Branching from Context Loading
    builder.add_conditional_edges(
        "load_context",
        route_request,
        {
            "skin_analysis": "skin_analysis",
            "product_research": "product_research",
            "routine": "routine",
            "daily_tracking": "daily_tracking",
            "effectiveness": "effectiveness",
            "reporting": "reporting",
            "chatbot": "chatbot",
            "end": END
        }
    )

    # Connected Pipeline from Skin Analysis
    builder.add_conditional_edges(
        "skin_analysis",
        route_after_skin_analysis,
        {
            "product_research": "product_research",
            "end": END
        }
    )

    # Product Research Pipeline Sequence
    builder.add_edge("product_research", "ingredient_research")
    builder.add_edge("ingredient_research", "safety_review")
    builder.add_edge("safety_review", "comparison")
    
    # After comparison, proceed to routine generation if requested, else END
    builder.add_conditional_edges(
        "comparison",
        route_after_comparison,
        {
            "routine": "routine",
            "end": END
        }
    )

    # Terminal nodes
    builder.add_edge("routine", END)
    builder.add_edge("daily_tracking", END)
    builder.add_edge("effectiveness", END)
    builder.add_edge("reporting", END)
    builder.add_edge("chatbot", END)

    return builder.compile()


skinmatch_orchestrator = build_orchestrator()
