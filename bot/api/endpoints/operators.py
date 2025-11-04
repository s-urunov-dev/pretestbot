"""API endpoints for OperatorProfile and OperatorReview models"""
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, Depends
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from bot.database.models.operator import OperatorProfile, OperatorReview
from bot.database.models.user import User, UserType
from bot.database.db import get_async_session
from bot.utils.dependencies import get_current_user, get_operator_user, get_admin_user
from bot.api.schemas import (
    OperatorProfileRead, OperatorProfileCreate, OperatorProfileUpdate,
    OperatorReviewRead, OperatorReviewCreate, OperatorReviewUpdate
)

router = APIRouter(prefix="/operators", tags=["operators"])


# OperatorProfile Endpoints
@router.get("/profiles", response_model=List[OperatorProfileRead])
async def list_operator_profiles(
    current_user: User = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: AsyncSession = Depends(get_async_session)
):
    """Get all operator profiles"""
    result = await session.execute(select(OperatorProfile).offset(skip).limit(limit))
    profiles = result.scalars().all()
    return profiles


@router.get("/profiles/{profile_id}", response_model=OperatorProfileRead)
async def get_operator_profile(
    profile_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """Get a specific operator profile"""
    result = await session.execute(select(OperatorProfile).where(OperatorProfile.id == profile_id))
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=404, detail="Operator profile not found")
    return profile


@router.get("/profiles/by-user/{operator_id}", response_model=OperatorProfileRead)
async def get_operator_profile_by_user(
    operator_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """Get operator profile by user ID"""
    result = await session.execute(
        select(OperatorProfile).where(OperatorProfile.operator_id == operator_id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=404, detail="Operator profile not found")
    return profile


@router.post("/profiles", response_model=OperatorProfileRead)
async def create_operator_profile(
    profile_data: OperatorProfileCreate,
    admin: User = Depends(get_admin_user),
    session: AsyncSession = Depends(get_async_session)
):
    """Create a new operator profile (admin only)"""
    result = await session.execute(
        select(OperatorProfile).where(OperatorProfile.operator_id == profile_data.operator_id)
    )
    existing = result.scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=400, detail="Operator profile already exists for this user")

    profile = OperatorProfile(**profile_data.model_dump())
    session.add(profile)
    await session.commit()
    await session.refresh(profile)
    return profile


@router.put("/profiles/{profile_id}", response_model=OperatorProfileRead)
async def update_operator_profile(
    profile_id: int,
    profile_data: OperatorProfileUpdate,
    admin: User = Depends(get_admin_user),
    session: AsyncSession = Depends(get_async_session)
):
    """Update an operator profile (admin only)"""
    result = await session.execute(select(OperatorProfile).where(OperatorProfile.id == profile_id))
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=404, detail="Operator profile not found")

    update_data = profile_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(profile, field, value)

    await session.commit()
    await session.refresh(profile)
    return profile


@router.delete("/profiles/{profile_id}")
async def delete_operator_profile(
    profile_id: int,
    admin: User = Depends(get_admin_user),
    session: AsyncSession = Depends(get_async_session)
):
    """Delete an operator profile (admin only)"""
    result = await session.execute(select(OperatorProfile).where(OperatorProfile.id == profile_id))
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=404, detail="Operator profile not found")

    await session.delete(profile)
    await session.commit()
    return {"detail": "Operator profile deleted successfully"}


@router.get("/top-rated", response_model=List[OperatorProfileRead])
async def get_top_rated_operators(
    current_user: User = Depends(get_current_user),
    limit: int = Query(10, ge=1, le=100),
    session: AsyncSession = Depends(get_async_session)
):
    """Get top-rated operators"""
    result = await session.execute(
        select(OperatorProfile).order_by(OperatorProfile.rating.desc()).limit(limit)
    )
    profiles = result.scalars().all()
    return profiles


# OperatorReview Endpoints
@router.get("/reviews", response_model=List[OperatorReviewRead])
async def list_operator_reviews(
    current_user: User = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: AsyncSession = Depends(get_async_session)
):
    """Get all operator reviews"""
    result = await session.execute(select(OperatorReview).offset(skip).limit(limit))
    reviews = result.scalars().all()
    return reviews


@router.get("/reviews/{review_id}", response_model=OperatorReviewRead)
async def get_operator_review(
    review_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """Get a specific operator review"""
    result = await session.execute(select(OperatorReview).where(OperatorReview.id == review_id))
    review = result.scalar_one_or_none()
    if not review:
        raise HTTPException(status_code=404, detail="Operator review not found")
    return review


@router.get("/reviews/by-operator/{operator_id}", response_model=List[OperatorReviewRead])
async def get_operator_reviews(
    operator_id: int,
    current_user: User = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: AsyncSession = Depends(get_async_session)
):
    """Get all reviews for a specific operator"""
    result = await session.execute(
        select(OperatorReview).where(OperatorReview.operator_id == operator_id).offset(skip).limit(limit)
    )
    reviews = result.scalars().all()
    return reviews


@router.get("/reviews/by-client/{client_id}", response_model=List[OperatorReviewRead])
async def get_client_reviews(
    client_id: int,
    current_user: User = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: AsyncSession = Depends(get_async_session)
):
    """Get all reviews given by a specific client"""
    result = await session.execute(
        select(OperatorReview).where(OperatorReview.client_id == client_id).offset(skip).limit(limit)
    )
    reviews = result.scalars().all()
    return reviews


@router.post("/reviews", response_model=OperatorReviewRead)
async def create_operator_review(
    review_data: OperatorReviewCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """Create a new operator review"""
    # Verify client is the current user
    if review_data.client_id != current_user.id and current_user.type not in [UserType.admin, UserType.grand]:
        raise HTTPException(status_code=403, detail="Not authorized to create review for another user")
    
    review = OperatorReview(**review_data.model_dump())
    session.add(review)
    await session.commit()
    await session.refresh(review)
    
    # Update operator rating
    result = await session.execute(
        select(func.avg(OperatorReview.rating)).where(OperatorReview.operator_id == review.operator_id)
    )
    avg_rating = result.scalar() or 0
    
    profile_result = await session.execute(
        select(OperatorProfile).where(OperatorProfile.id == review.operator_id)
    )
    profile = profile_result.scalar_one_or_none()
    if profile:
        profile.rating = float(avg_rating)
        profile.total_reviews = await session.execute(
            select(func.count(OperatorReview.id)).where(OperatorReview.operator_id == review.operator_id)
        ).then(lambda r: r.scalar())
        session.add(profile)
        await session.commit()
    
    return review


@router.put("/reviews/{review_id}", response_model=OperatorReviewRead)
async def update_operator_review(
    review_id: int,
    review_data: OperatorReviewUpdate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """Update an operator review"""
    result = await session.execute(select(OperatorReview).where(OperatorReview.id == review_id))
    review = result.scalar_one_or_none()
    if not review:
        raise HTTPException(status_code=404, detail="Operator review not found")

    # Only client or admin can update
    if review.client_id != current_user.id and current_user.type not in [UserType.admin, UserType.grand]:
        raise HTTPException(status_code=403, detail="Not authorized")

    update_data = review_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(review, field, value)

    await session.commit()
    await session.refresh(review)
    return review


@router.delete("/reviews/{review_id}")
async def delete_operator_review(
    review_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """Delete an operator review"""
    result = await session.execute(select(OperatorReview).where(OperatorReview.id == review_id))
    review = result.scalar_one_or_none()
    if not review:
        raise HTTPException(status_code=404, detail="Operator review not found")

    # Only client, admin or grand can delete
    if review.client_id != current_user.id and current_user.type not in [UserType.admin, UserType.grand]:
        raise HTTPException(status_code=403, detail="Not authorized")

    await session.delete(review)
    await session.commit()
    return {"detail": "Operator review deleted successfully"}
