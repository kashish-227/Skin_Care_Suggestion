import uuid
from typing import Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.profile_repository import ProfileRepository
from app.repositories.analysis_repository import AnalysisRepository
from app.repositories.routine_repository import RoutineRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.tracking_repository import TrackingRepository
from app.agents.state import SkinMatchState


class ProfileContextAgent:
    """Deterministic agent that loads persistent user data from PostgreSQL into the shared state."""

    @staticmethod
    async def load_context(state: SkinMatchState, db: AsyncSession) -> Dict[str, Any]:
        user_id_str = state.get("user_id")
        if not user_id_str:
            return {"errors": ["Missing user_id in workflow state"]}

        user_uuid = uuid.UUID(user_id_str)
        
        # 1. Profile
        profile_repo = ProfileRepository(db)
        profile = await profile_repo.get_by_user_id(user_uuid)
        profile_data = {}
        if profile:
            profile_data = {
                "age_range": profile.age_range,
                "country": profile.country,
                "currency": profile.currency,
                "budget": profile.budget,
                "skin_type": profile.skin_type,
                "concerns": profile.concerns or [],
                "undertone_estimate": profile.undertone_estimate,
                "sensitivities": profile.sensitivities or []
            }

        # 2. Latest Skin Analysis
        analysis_repo = AnalysisRepository(db)
        latest_analysis = await analysis_repo.get_latest(user_uuid)
        analysis_data = {}
        if latest_analysis:
            analysis_data = {
                "id": str(latest_analysis.id),
                "image_object_key": latest_analysis.image_object_key,
                "image_quality": latest_analysis.image_quality,
                "confidence": latest_analysis.confidence,
                "analysis": latest_analysis.analysis_json,
                "created_at": latest_analysis.created_at.isoformat()
            }

        # 3. Active Routine
        routine_repo = RoutineRepository(db)
        active_routine = await routine_repo.get_active_routine(user_uuid)
        routine_data = {}
        if active_routine:
            routine_data = {
                "id": str(active_routine.id),
                "routine_name": active_routine.routine_name,
                "morning_steps": active_routine.morning_steps,
                "evening_steps": active_routine.evening_steps,
                "version": active_routine.version,
                "guidance_notes": active_routine.guidance_notes
            }

        # 4. User's Personal Products
        product_repo = ProductRepository(db)
        products = await product_repo.get_user_products(user_uuid)
        user_products_data = [
            {
                "id": str(p.id),
                "product_name": p.product_name,
                "brand": p.brand,
                "category": p.category,
                "ingredients": p.ingredients,
                "usage_frequency": p.usage_frequency,
                "status": p.status,
                "notes": p.notes
            }
            for p in products
        ]

        # 5. Tracking history (last 14 days)
        tracking_repo = TrackingRepository(db)
        tracking_history = await tracking_repo.get_history(user_uuid, limit=14)
        history_data = [
            {
                "id": str(t.id),
                "log_date": t.log_date.isoformat(),
                "user_observations": t.user_observations,
                "irritation_report": t.irritation_report,
                "products_used_ids": t.products_used_ids
            }
            for t in tracking_history
        ]

        return {
            "user_profile": profile_data,
            "skin_analysis": analysis_data,
            "current_routine": routine_data,
            "user_products": user_products_data,
            "skin_history": history_data,
            "completed_steps": ["profile_context_loaded"]
        }

