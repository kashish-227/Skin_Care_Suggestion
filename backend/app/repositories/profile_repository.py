import uuid
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.skin_profile import SkinProfile
from app.schemas.profile import SkinProfileUpdate


class ProfileRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_user_id(self, user_id: uuid.UUID) -> Optional[SkinProfile]:
        stmt = select(SkinProfile).where(SkinProfile.user_id == user_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_or_create(self, user_id: uuid.UUID) -> SkinProfile:
        profile = await self.get_by_user_id(user_id)
        if not profile:
            profile = SkinProfile(user_id=user_id)
            self.db.add(profile)
            await self.db.flush()
            await self.db.refresh(profile)
        return profile

    async def update(self, user_id: uuid.UUID, update_data: SkinProfileUpdate) -> SkinProfile:
        profile = await self.get_or_create(user_id)
        data = update_data.model_dump(exclude_unset=True)
        for key, value in data.items():
            setattr(profile, key, value)
        await self.db.flush()
        await self.db.refresh(profile)
        return profile

