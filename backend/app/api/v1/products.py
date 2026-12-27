import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.repositories.product_repository import ProductRepository
from app.agents.orchestrator import skinmatch_orchestrator
from app.schemas.product import (
    ProductResearchRequest,
    ProductResearchResponse,
    ProductRecommendationItem,
    DiscoveredProductResponse,
    UserProductCreate,
    UserProductUpdate,
    UserProductResponse,
    ProductUsageLogCreate,
    ProductUsageLogResponse
)

router = APIRouter(tags=["Products & Research"])


@router.post("/products/research", response_model=ProductResearchResponse)
async def research_products(
    req: ProductResearchRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    session_id = str(uuid.uuid4())
    initial_state = {
        "request_id": session_id,
        "user_id": str(current_user.id),
        "request_type": "product_research",
        "research_query": {
            "category": req.category,
            "skincare_goal": req.skincare_goal
        },
        "errors": [],
        "completed_steps": []
    }

    final_state = await skinmatch_orchestrator.ainvoke(
        initial_state,
        config={"configurable": {"db": db}}
    )

    comparison_results = final_state.get("comparison_results") or []
    ingredient_research = final_state.get("ingredient_research") or []
    safety_results = final_state.get("safety_results") or []

    repo = ProductRepository(db)
    items = []

    for item in comparison_results[:req.max_results]:
        prod_data = item["product"]
        # Save to discovered products cache
        saved_prod = await repo.save_discovered_product(prod_data)
        
        # Save recommendation record linked to user
        await repo.save_recommendation(
            user_id=current_user.id,
            discovered_product_id=saved_prod.id,
            reason=item["recommendation_reason"],
            session_id=session_id
        )

        items.append(ProductRecommendationItem(
            product=DiscoveredProductResponse(
                id=saved_prod.id,
                product_name=saved_prod.product_name,
                brand=saved_prod.brand,
                category=saved_prod.category,
                description=saved_prod.description,
                ingredient_data=saved_prod.ingredient_data,
                source_url=saved_prod.source_url,
                retailer_url=saved_prod.retailer_url,
                price=saved_prod.price,
                currency=saved_prod.currency,
                verification_status=saved_prod.verification_status,
                retrieved_at=saved_prod.retrieved_at,
                expires_at=saved_prod.expires_at
            ),
            recommendation_reason=item["recommendation_reason"],
            pros=item["pros"],
            cautions=item["cautions"],
            suitability_match=item["suitability_match"]
        ))

    return ProductResearchResponse(
        research_id=session_id,
        category=req.category,
        recommendations=items,
        ingredients_reviewed=[i.get("title", "") for i in ingredient_research],
        safety_notes=[s.get("safety_clearance", "") for s in safety_results],
        total_found=len(items)
    )


# Personal Product Library
@router.post("/user-products", response_model=UserProductResponse, status_code=status.HTTP_201_CREATED)
async def add_personal_product(
    data: UserProductCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    repo = ProductRepository(db)
    created = await repo.create_user_product(current_user.id, data)
    return created


@router.get("/user-products", response_model=List[UserProductResponse])
async def list_personal_products(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    repo = ProductRepository(db)
    return await repo.get_user_products(current_user.id)


@router.put("/user-products/{product_id}", response_model=UserProductResponse)
async def update_personal_product(
    product_id: uuid.UUID,
    data: UserProductUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    repo = ProductRepository(db)
    updated = await repo.update_user_product(current_user.id, product_id, data)
    if not updated:
        raise HTTPException(status_code=404, detail="Product not found.")
    return updated


@router.delete("/user-products/{product_id}")
async def delete_personal_product(
    product_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    repo = ProductRepository(db)
    success = await repo.delete_user_product(current_user.id, product_id)
    if not success:
        raise HTTPException(status_code=404, detail="Product not found.")
    return {"message": "Product removed from library."}


# Usage logs
@router.post("/user-products/{product_id}/usage", response_model=ProductUsageLogResponse)
async def log_product_usage(
    product_id: uuid.UUID,
    data: ProductUsageLogCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    repo = ProductRepository(db)
    prod = await repo.get_user_product_by_id(current_user.id, product_id)
    if not prod:
        raise HTTPException(status_code=404, detail="Product not found in personal library.")
    log = await repo.add_usage_log(current_user.id, product_id, data)
    return log


@router.get("/user-products/{product_id}/usage", response_model=List[ProductUsageLogResponse])
async def get_product_usage_history(
    product_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    repo = ProductRepository(db)
    return await repo.get_usage_logs(current_user.id, product_id)

