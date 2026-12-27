from typing import List, Dict, Any, Optional, TypedDict, Annotated
from pydantic import BaseModel, Field
import operator


class SkinMatchState(TypedDict, total=False):
    # Identifiers & routing
    request_id: str
    user_id: str
    request_type: str # skin_analysis, product_research, routine_generation, daily_tracking, effectiveness, report, chatbot
    current_step: str

    # Context loaded by Profile Context Agent
    user_profile: Dict[str, Any]
    skin_analysis: Dict[str, Any]
    skin_history: List[Dict[str, Any]]
    current_routine: Dict[str, Any]
    user_products: List[Dict[str, Any]]
    product_usage_history: List[Dict[str, Any]]

    # Workflows input/output
    image_object_key: Optional[str]
    image_bytes: Optional[bytes]
    analysis_output: Dict[str, Any]
    face_geometry: Optional[Dict[str, Any]]
    generate_routine_after_analysis: Optional[bool]

    # Product Research
    research_query: Dict[str, Any]
    discovered_products: List[Dict[str, Any]]
    ingredient_research: List[Dict[str, Any]]
    safety_results: List[Dict[str, Any]]
    comparison_results: List[Dict[str, Any]]
    final_recommendations: List[Dict[str, Any]]

    # Routine Generation
    generated_routine: Dict[str, Any]

    # Daily Tracking
    daily_tracking_input: Dict[str, Any]
    daily_tracking_result: Dict[str, Any]

    # Effectiveness & Reports
    effectiveness_result: Dict[str, Any]
    report_result: Dict[str, Any]

    # Chatbot
    chatbot_question: Optional[str]
    chatbot_response: Optional[str]
    chat_intent: Optional[str]
    context_sources_used: List[str]

    # System tracking
    messages: Annotated[List[Dict[str, Any]], operator.add]
    errors: Annotated[List[str], operator.add]
    completed_steps: Annotated[List[str], operator.add]
    requires_user_input: bool

