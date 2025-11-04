"""Support ticket and chat endpoints"""
from typing import List
from fastapi import APIRouter, HTTPException, Query, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from datetime import datetime

from bot.database.models.chat import ChatMessage, SupportTicket, TicketStatus, OperatorQueue
from bot.database.models.user import User, UserType
from bot.database.db import get_async_session
from bot.utils.dependencies import get_current_user, get_operator_user, get_admin_user
from bot.api.schemas import (
    ChatMessageRead, ChatMessageCreate, SupportTicketRead, 
    SupportTicketCreate, SupportTicketUpdate, OperatorQueueRead
)

router = APIRouter(prefix="/support", tags=["support"])

# Ticket Endpoints
@router.post("/tickets", response_model=SupportTicketRead)
async def create_ticket(
    ticket_data: SupportTicketCreate,
    current_user: User = Depends(get_current_user)
):
    """Create support ticket"""
    ticket = await SupportTicket.create(
        user_id=current_user.id,
        title=ticket_data.title,
        description=ticket_data.description,
        category=ticket_data.category,
        priority=ticket_data.priority,
        status=TicketStatus.open
    )
    return ticket

@router.get("/tickets", response_model=List[SupportTicketRead])
async def get_user_tickets(
    current_user: User = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000)
):
    """Get user's support tickets"""
    tickets = await SupportTicket.filter(user_id=current_user.id)
    return sorted(tickets, key=lambda x: x.created_at, reverse=True)[skip:skip+limit]

@router.get("/tickets/{ticket_id}", response_model=SupportTicketRead)
async def get_ticket(
    ticket_id: int,
    current_user: User = Depends(get_current_user)
):
    """Get specific ticket"""
    ticket = await SupportTicket.get(id=ticket_id)
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    # Check authorization
    if current_user.type == UserType.user and ticket.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this ticket"
        )

    return ticket

@router.put("/tickets/{ticket_id}", response_model=SupportTicketRead)
async def update_ticket(
    ticket_id: int,
    ticket_data: SupportTicketUpdate,
    current_user: User = Depends(get_operator_user)
):
    """Update ticket status (operators and admins)"""
    ticket = await SupportTicket.get(id=ticket_id)
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    # Update allowed fields
    updates = {"updated_at": datetime.utcnow()}
    if ticket_data.status:
        updates["status"] = ticket_data.status
        if ticket_data.status == TicketStatus.closed:
            updates["closed_at"] = datetime.utcnow()

    if ticket_data.assigned_operator_id:
        updates["assigned_operator_id"] = ticket_data.assigned_operator_id

    if ticket_data.priority:
        updates["priority"] = ticket_data.priority

    await ticket.update(**updates)
    return ticket

# Chat Message Endpoints
@router.post("/messages", response_model=ChatMessageRead)
async def send_message(
    message_data: ChatMessageCreate,
    current_user: User = Depends(get_current_user)
):
    """Send message in ticket"""
    ticket = await SupportTicket.get(id=message_data.ticket_id)

    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    if current_user.type == UserType.user and ticket.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to message this ticket"
        )

    message = await ChatMessage.create(
        ticket_id=message_data.ticket_id,
        sender_id=current_user.id,
        message_type=message_data.message_type,
        content=message_data.content,
        file_url=message_data.file_url
    )
    return message

@router.get("/messages/{ticket_id}", response_model=List[ChatMessageRead])
async def get_ticket_messages(
    ticket_id: int,
    current_user: User = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000)
):
    """Get messages for ticket"""
    ticket = await SupportTicket.get(id=ticket_id)

    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    # Check authorization
    if current_user.type == UserType.user and ticket.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized"
        )

    messages = await ChatMessage.filter(ticket_id=ticket_id)
    return sorted(messages, key=lambda x: x.created_at)[skip:skip+limit]

# Operator Queue Endpoints
@router.get("/queue/status", response_model=OperatorQueueRead)
async def get_operator_queue_status(
    operator: User = Depends(get_operator_user)
):
    """Get operator's queue status"""
    queue, created = await OperatorQueue.get_or_create(
        operator_id=operator.id,
        defaults={"is_available": True}
    )
    return queue

@router.put("/queue/availability")
async def toggle_operator_availability(
    is_available: bool,
    operator: User = Depends(get_operator_user)
):
    """Toggle operator availability"""
    queue, created = await OperatorQueue.get_or_create(
        operator_id=operator.id,
        defaults={"is_available": is_available}
    )

    if not created:
        await queue.update(
            is_available=is_available,
            status_updated_at=datetime.utcnow()
        )

    return {"is_available": queue.is_available}

@router.get("/queue/available-operators", response_model=List[OperatorQueueRead])
async def get_available_operators():
    """Get list of available operators for assignment"""
    queues = await OperatorQueue.filter(is_available=True, is_busy=False)
    return sorted(queues, key=lambda x: x.active_tickets_count)
