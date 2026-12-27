from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.repositories.profile_repository import ProfileRepository
from app.schemas.profile import SkinProfileUpdate, SkinProfileResponse

router = APIRouter(prefix="/profile", tags=["Skin Profile"])


@router.get("/me", response_model=SkinProfileResponse)
async def get_my_profile(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    repo = ProfileRepository(db)
    profile = await repo.get_or_create(current_user.id)
    return profile


@router.put("/me", response_model=SkinProfileResponse)
async def update_my_profile(
    update_data: SkinProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    repo = ProfileRepository(db)
    updated = await repo.update(current_user.id, update_data)
    return updated

