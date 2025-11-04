"""API endpoints for ChannelAccess model"""
from typing import List
from fastapi import APIRouter, HTTPException, Query, Depends
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from bot.database.models.channel import ChannelAccess
from bot.database.db import get_async_session
from bot.api.schemas import ChannelAccessRead, ChannelAccessCreate, ChannelAccessUpdate

router = APIRouter(prefix="/channel-access", tags=["channel-access"])


@router.get("", response_model=List[ChannelAccessRead])
async def list_channel_access(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: AsyncSession = Depends(get_async_session)
):
    """Get all channel access records"""
    result = await session.execute(select(ChannelAccess).offset(skip).limit(limit))
    accesses = result.scalars().all()
    return accesses


@router.get("/{access_id}", response_model=ChannelAccessRead)
async def get_channel_access(
    access_id: int,
    session: AsyncSession = Depends(get_async_session)
):
    """Get a specific channel access record"""
    result = await session.execute(select(ChannelAccess).where(ChannelAccess.id == access_id))
    access = result.scalar_one_or_none()
    if not access:
        raise HTTPException(status_code=404, detail="Channel access record not found")
    return access


@router.get("/user/{user_id}", response_model=List[ChannelAccessRead])
async def get_user_channel_access(
    user_id: int,
    session: AsyncSession = Depends(get_async_session)
):
    """Get all channel access records for a user"""
    result = await session.execute(
        select(ChannelAccess).where(ChannelAccess.user_id == user_id)
    )
    accesses = result.scalars().all()
    return accesses


@router.post("", response_model=ChannelAccessRead)
async def create_channel_access(
    access_data: ChannelAccessCreate,
    session: AsyncSession = Depends(get_async_session)
):
    """Create a new channel access request"""
    access = ChannelAccess(**access_data.model_dump())
    session.add(access)
    await session.commit()
    await session.refresh(access)
    return access


@router.put("/{access_id}", response_model=ChannelAccessRead)
async def update_channel_access(
    access_id: int,
    access_data: ChannelAccessUpdate,
    session: AsyncSession = Depends(get_async_session)
):
    """Update a channel access record"""
    result = await session.execute(select(ChannelAccess).where(ChannelAccess.id == access_id))
    access = result.scalar_one_or_none()
    if not access:
        raise HTTPException(status_code=404, detail="Channel access record not found")

    update_data = access_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(access, field, value)

    await session.commit()
    await session.refresh(access)
    return access


@router.post("/{access_id}/approve", response_model=ChannelAccessRead)
async def approve_channel_access(
    access_id: int,
    days: int = Query(30, ge=1),
    session: AsyncSession = Depends(get_async_session)
):
    """Approve a channel access request"""
    result = await session.execute(select(ChannelAccess).where(ChannelAccess.id == access_id))
    access = result.scalar_one_or_none()
    if not access:
        raise HTTPException(status_code=404, detail="Channel access record not found")

    approved_at = datetime.now()
    expire_at = approved_at + timedelta(days=days)

    access.approved_at = approved_at
    access.expire_at = expire_at
    access.is_active = True

    await session.commit()
    await session.refresh(access)
    return access


@router.delete("/{access_id}")
async def delete_channel_access(
    access_id: int,
    session: AsyncSession = Depends(get_async_session)
):
    """Delete a channel access record"""
    result = await session.execute(select(ChannelAccess).where(ChannelAccess.id == access_id))
    access = result.scalar_one_or_none()
    if not access:
        raise HTTPException(status_code=404, detail="Channel access record not found")

    await session.delete(access)
    await session.commit()
    return {"detail": "Channel access record deleted successfully"}


@router.get("/active/all", response_model=List[ChannelAccessRead])
async def get_active_accesses(
    session: AsyncSession = Depends(get_async_session)
):
    """Get all active channel accesses"""
    result = await session.execute(
        select(ChannelAccess).where(ChannelAccess.is_active == True)
    )
    accesses = result.scalars().all()
    return accesses
