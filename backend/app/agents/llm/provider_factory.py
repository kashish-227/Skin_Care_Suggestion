import os
from typing import Optional
from app.core.config import settings
from app.core.logging import logger

class LLMProviderFactory:
    @staticmethod
    def get_vision_model():
        api_key = settings.GOOGLE_API_KEY or os.environ.get("GOOGLE_API_KEY")
        if api_key:
            try:
                from langchain_google_genai import ChatGoogleGenerativeAI
                model_name = settings.GEMINI_MODEL
                if "1.5" in model_name or "2.0" in model_name or "2.5" in model_name:
                    model_name = "gemini-3.5-flash"
                return ChatGoogleGenerativeAI(
                    model=model_name,
                    google_api_key=api_key,
                    temperature=0.2
                )
            except Exception as e:
                logger.error(f"Failed to initialize Gemini Vision: {e}")
        return None

    @staticmethod
    def get_reasoning_model():
        # Check Groq first if preferred
        if settings.DEFAULT_LLM_PROVIDER == "groq" and (settings.GROQ_API_KEY or os.environ.get("GROQ_API_KEY")):
            try:
                from langchain_groq import ChatGroq
                return ChatGroq(
                    model_name=settings.GROQ_MODEL,
                    groq_api_key=settings.GROQ_API_KEY or os.environ.get("GROQ_API_KEY"),
                    temperature=0.3
                )
            except Exception as e:
                logger.error(f"Failed to initialize Groq: {e}")

        # Fallback to Gemini
        api_key = settings.GOOGLE_API_KEY or os.environ.get("GOOGLE_API_KEY")
        if api_key:
            try:
                from langchain_google_genai import ChatGoogleGenerativeAI
                model_name = settings.GEMINI_MODEL
                if "1.5" in model_name or "2.0" in model_name or "2.5" in model_name:
                    model_name = "gemini-3.5-flash"
                return ChatGoogleGenerativeAI(
                    model=model_name,
                    google_api_key=api_key,
                    temperature=0.3
                )
            except Exception as e:
                logger.error(f"Failed to initialize Gemini LLM: {e}")

        return None

