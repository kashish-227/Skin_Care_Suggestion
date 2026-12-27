import json
from typing import Dict, Any, List
from app.agents.state import SkinMatchState
from app.agents.llm.provider_factory import LLMProviderFactory
from app.core.logging import logger


class ChatbotAgent:
    @staticmethod
    async def chat(state: SkinMatchState) -> Dict[str, Any]:
        question = state.get("chatbot_question") or ""
        profile = state.get("user_profile") or {}
        analysis = state.get("skin_analysis") or {}
        routine = state.get("current_routine") or {}
        products = state.get("user_products") or []
        history = state.get("skin_history") or []

        context_sources = []
        if profile:
            context_sources.append("Personal Skin Profile")
        if analysis:
            context_sources.append("Baseline Skin Analysis")
        if routine:
            context_sources.append("Current Skincare Routine")
        if products:
            context_sources.append("Personal Product Library")
        if history:
            context_sources.append("Daily Skin Tracking History")

        llm = LLMProviderFactory.get_reasoning_model()

        # Build comprehensive prompt containing authenticated user's real application context
        system_prompt = (
            "You are SkinMatch AI, an empathetic, highly knowledgeable cosmetic skincare assistant. "
            "You have access to the user's authentic saved application context. "
            "RULES:\n"
            "1. Answer specifically using the user's saved profile, analysis, routine, and product history.\n"
            "2. Never ask them to re-upload photos or re-tell their skin type if it is already in the context.\n"
            "3. Do not diagnose medical conditions. Provide cosmetic and ingredient guidance.\n"
            "4. Be concise, clear, and reassuring.\n\n"
            f"USER CONTEXT:\n"
            f"- Skin Profile: {json.dumps(profile)}\n"
            f"- Baseline Analysis: {json.dumps(analysis.get('analysis', {}))}\n"
            f"- Current Active Routine: {json.dumps(routine)}\n"
            f"- Personal Products In Use: {json.dumps([p.get('product_name') for p in products])}\n"
            f"- Recent Tracking Logs: {len(history)} entries recorded.\n"
        )

        reply = ""
        intent = "general_consultation"

        if llm:
            try:
                messages = [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": question}
                ]
                res = await llm.ainvoke(messages)
                if isinstance(res.content, str):
                    reply = res.content
                elif isinstance(res.content, list):
                    parts = []
                    for part in res.content:
                        if isinstance(part, dict) and "text" in part:
                            parts.append(part["text"])
                        elif isinstance(part, str):
                            parts.append(part)
                    reply = "".join(parts) if parts else str(res.content)
                else:
                    reply = str(res.content)
            except Exception as e:
                logger.warning(f"Chatbot LLM call failed, generating grounded contextual response: {e}")

        if not reply:
            q_lower = question.lower()
            skin_type = profile.get("skin_type", "combination")
            concerns_str = ", ".join(profile.get("concerns", [])) or "general maintenance"

            if "routine" in q_lower or "step" in q_lower:
                intent = "routine_inquiry"
                if routine and routine.get("morning_steps"):
                    m_steps = ", ".join([s.get("product_type", "") for s in routine.get("morning_steps", [])])
                    e_steps = ", ".join([s.get("product_type", "") for s in routine.get("evening_steps", [])])
                    reply = (
                        f"Based on your {skin_type} skin profile and concerns ({concerns_str}), your current active routine consists of:\n\n"
                        f"• **Morning (AM):** {m_steps}\n"
                        f"• **Evening (PM):** {e_steps}\n\n"
                        f"Every step is formulated to maintain your barrier while managing your focus areas."
                    )
                else:
                    reply = (
                        f"You have a **{skin_type}** skin profile with concerns: **{concerns_str}**. "
                        "You haven't generated a personalized routine yet. Would you like me to generate your morning and evening routine now?"
                    )
            elif "product" in q_lower or "cleanser" in q_lower or "moisturizer" in q_lower or "serum" in q_lower:
                intent = "product_inquiry"
                user_prods = [f"{p.get('brand')} {p.get('product_name')}" for p in products]
                prods_str = ", ".join(user_prods) if user_prods else "no personal products logged yet"
                reply = (
                    f"Looking at your personal library, you currently have logged: {prods_str}. "
                    f"For your {skin_type} skin, we ensure every recommendation respects your reported sensitivities: {profile.get('sensitivities', ['None listed'])}."
                )
            elif "analysis" in q_lower or "image" in q_lower or "skin tone" in q_lower:
                intent = "analysis_inquiry"
                obs = analysis.get("analysis", {}).get("observations", [])
                obs_summary = "; ".join([o.get("description", "") for o in obs]) if obs else "Balanced surface appearance"
                reply = (
                    f"Your baseline skin analysis shows: {obs_summary}. "
                    f"Estimated tone: {analysis.get('analysis', {}).get('skin_tone_estimate', 'Medium')}, "
                    f"Undertone: {analysis.get('analysis', {}).get('undertone_estimate', 'Neutral')}. "
                    "You don't need to upload another photo unless you'd like to log today's progress!"
                )
            else:
                reply = (
                    f"Hello! I'm reviewing your saved profile ({skin_type} skin, focusing on {concerns_str}). "
                    "How can I assist you today with your skincare routine, product choices, or progress tracking?"
                )

        suggested_actions = [
            "View Personalized Routine",
            "Discover Suitable Products",
            "Log Today's Skin Condition"
        ]

        return {
            "chatbot_response": reply,
            "chat_intent": intent,
            "context_sources_used": context_sources,
            "completed_steps": ["chatbot_response_generated"]
        }

