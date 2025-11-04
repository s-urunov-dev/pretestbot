"""Chat and support ticket models"""
from enum import Enum
from datetime import datetime
from typing import Optional, List, TYPE_CHECKING
from sqlmodel import Field, Relationship

from bot.database.base import BaseORM

if TYPE_CHECKING:
    from bot.database.models.user import User

class MessageType(str, Enum):
    text = "text"
    image = "image"
    file = "file"
    audio = "audio"

class TicketStatus(str, Enum):
    open = "open"
    in_progress = "in_progress"
    waiting_client = "waiting_client"
    waiting_operator = "waiting_operator"
    closed = "closed"
    resolved = "resolved"

class TicketPriority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    urgent = "urgent"

class ChatMessage(BaseORM, table=True):
    """Chat message model"""
    id: Optional[int] = Field(default=None, primary_key=True)
    
    ticket_id: int = Field(foreign_key="supportticket.id", index=True)
    ticket: "SupportTicket" = Relationship(back_populates="messages")

    sender_id: int = Field(foreign_key="user.id", index=True)
    sender: "User" = Relationship(back_populates="sent_messages")

    message_type: MessageType = Field(default=MessageType.text)
    content: str
    file_url: Optional[str] = None

    is_read: bool = Field(default=False)
    read_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    edited_at: Optional[datetime] = None

class SupportTicket(BaseORM, table=True):
    """Support ticket model"""
    id: Optional[int] = Field(default=None, primary_key=True)

    user_id: int = Field(foreign_key="user.id", index=True)
    user: "User" = Relationship(back_populates="support_tickets")

    assigned_operator_id: Optional[int] = Field(
        default=None,
        index=True,
        description="Assigned operator ID"
    )

    title: str = Field(index=True)
    description: str
    category: str = Field(default="general")

    status: TicketStatus = Field(default=TicketStatus.open, index=True)
    priority: TicketPriority = Field(default=TicketPriority.medium, index=True)

    messages: List[ChatMessage] = Relationship(back_populates="ticket", cascade_delete=True)

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    closed_at: Optional[datetime] = None

    operator_rating: Optional[int] = Field(None, ge=1, le=5)
    rating_comment: Optional[str] = None

class OperatorQueue(BaseORM, table=True):
    """Operator queue management model"""
    id: Optional[int] = Field(default=None, primary_key=True)

    operator_id: int = Field(foreign_key="user.id", unique=True, index=True)
    
    active_tickets_count: int = Field(default=0)
    max_concurrent_tickets: int = Field(default=5)
    is_available: bool = Field(default=True)
    is_busy: bool = Field(default=False)
    
    estimated_wait_time: int = Field(default=0, description="In seconds")
    average_response_time: float = Field(default=0.0, description="In seconds")
    
    last_activity_at: datetime = Field(default_factory=datetime.utcnow)
    status_updated_at: datetime = Field(default_factory=datetime.utcnow)
