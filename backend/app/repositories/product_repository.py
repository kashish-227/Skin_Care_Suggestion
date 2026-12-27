import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.product import DiscoveredProduct, UserProductRecommendation
from app.models.user_product import UserProduct, ProductUsageLog
from app.schemas.product import UserProductCreate, UserProductUpdate, ProductUsageLogCreate


class ProductRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    # Discovered Products
    async def save_discovered_product(self, product_data: dict) -> DiscoveredProduct:
        data = dict(product_data)
        # Normalize datetime fields to datetime objects
        for dt_field in ["retrieved_at", "expires_at"]:
            val = data.get(dt_field)
            if isinstance(val, str):
                try:
                    data[dt_field] = datetime.fromisoformat(val)
                except Exception:
                    data[dt_field] = datetime.utcnow()
            elif val is None and dt_field == "retrieved_at":
                data[dt_field] = datetime.utcnow()

        # Filter only valid columns on DiscoveredProduct
        valid_cols = {
            "id", "product_name", "brand", "category", "description",
            "ingredient_data", "source_url", "retailer_url", "price",
            "currency", "verification_status", "retrieved_at", "expires_at"
        }
        cleaned_data = {k: v for k, v in data.items() if k in valid_cols}

        # Check if already exists by product_name and brand
        stmt = select(DiscoveredProduct).where(
            DiscoveredProduct.product_name == cleaned_data["product_name"],
            DiscoveredProduct.brand == cleaned_data["brand"]
        )
        res = await self.db.execute(stmt)
        existing = res.scalar_one_or_none()
        if existing:
            for k, v in cleaned_data.items():
                if k != "id":
                    setattr(existing, k, v)
            await self.db.flush()
            await self.db.refresh(existing)
            return existing

        product = DiscoveredProduct(**cleaned_data)
        self.db.add(product)
        await self.db.flush()
        await self.db.refresh(product)
        return product

    async def get_discovered_by_id(self, product_id: uuid.UUID) -> Optional[DiscoveredProduct]:
        stmt = select(DiscoveredProduct).where(DiscoveredProduct.id == product_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def save_recommendation(
        self,
        user_id: uuid.UUID,
        discovered_product_id: uuid.UUID,
        reason: str,
        session_id: Optional[str] = None
    ) -> UserProductRecommendation:
        rec = UserProductRecommendation(
            user_id=user_id,
            discovered_product_id=discovered_product_id,
            recommendation_reason=reason,
            research_session_id=session_id
        )
        self.db.add(rec)
        await self.db.flush()
        await self.db.refresh(rec)
        return rec

    async def get_user_recommendations(self, user_id: uuid.UUID, limit: int = 20) -> List[UserProductRecommendation]:
        stmt = select(UserProductRecommendation).where(
            UserProductRecommendation.user_id == user_id
        ).order_by(desc(UserProductRecommendation.created_at)).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    # User's Personal Product Library
    async def create_user_product(self, user_id: uuid.UUID, data: UserProductCreate) -> UserProduct:
        product = UserProduct(user_id=user_id, **data.model_dump())
        self.db.add(product)
        await self.db.flush()
        await self.db.refresh(product)
        return product

    async def get_user_products(self, user_id: uuid.UUID) -> List[UserProduct]:
        stmt = select(UserProduct).where(
            UserProduct.user_id == user_id
        ).order_by(desc(UserProduct.created_at))
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_user_product_by_id(self, user_id: uuid.UUID, product_id: uuid.UUID) -> Optional[UserProduct]:
        stmt = select(UserProduct).where(
            UserProduct.id == product_id,
            UserProduct.user_id == user_id
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def update_user_product(
        self, user_id: uuid.UUID, product_id: uuid.UUID, data: UserProductUpdate
    ) -> Optional[UserProduct]:
        product = await self.get_user_product_by_id(user_id, product_id)
        if not product:
            return None
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(product, k, v)
        await self.db.flush()
        await self.db.refresh(product)
        return product

    async def delete_user_product(self, user_id: uuid.UUID, product_id: uuid.UUID) -> bool:
        product = await self.get_user_product_by_id(user_id, product_id)
        if not product:
            return False
        await self.db.delete(product)
        await self.db.flush()
        return True

    # Usage logs
    async def add_usage_log(
        self, user_id: uuid.UUID, product_id: uuid.UUID, log_data: ProductUsageLogCreate
    ) -> ProductUsageLog:
        log = ProductUsageLog(
            user_id=user_id,
            user_product_id=product_id,
            **log_data.model_dump()
        )
        self.db.add(log)
        await self.db.flush()
        await self.db.refresh(log)
        return log

    async def get_usage_logs(
        self, user_id: uuid.UUID, product_id: Optional[uuid.UUID] = None, limit: int = 50
    ) -> List[ProductUsageLog]:
        stmt = select(ProductUsageLog).where(ProductUsageLog.user_id == user_id)
        if product_id:
            stmt = stmt.where(ProductUsageLog.user_product_id == product_id)
        stmt = stmt.order_by(desc(ProductUsageLog.usage_date)).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

