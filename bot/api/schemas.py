"""Pydantic schemas for API responses and requests"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel
from bot.database.models.user import UserType
from bot.database.models.payment import PaymentStatus, PaymentMethod
from bot.database.models.chat import MessageType, TicketStatus, TicketPriority

# User Schemas
class UserRead(BaseModel):
    id: int
    telegram_id: int
    username: Optional[str]
    full_name: Optional[str]
    language_code: Optional[str]
    language: str
    phone_number: Optional[str]
    source: Optional[str]
    type: UserType
    is_registered: bool
    is_active: bool
    joined_at: datetime

    class Config:
        from_attributes = True


class UserCreate(BaseModel):
    telegram_id: int
    username: Optional[str] = None
    full_name: Optional[str] = None
    language_code: Optional[str] = None
    language: str = "en"
    phone_number: Optional[str] = None
    source: Optional[str] = None
    type: UserType = UserType.user
    is_registered: bool = False


class UserUpdate(BaseModel):
    username: Optional[str] = None
    full_name: Optional[str] = None
    language: Optional[str] = None
    phone_number: Optional[str] = None
    source: Optional[str] = None
    type: Optional[UserType] = None
    is_registered: Optional[bool] = None


# ChannelAccess Schemas
class ChannelAccessRead(BaseModel):
    id: int
    user_id: int
    requested_at: datetime
    approved_at: Optional[datetime]
    expire_at: Optional[datetime]
    is_active: bool

    class Config:
        from_attributes = True


class ChannelAccessCreate(BaseModel):
    user_id: int


class ChannelAccessUpdate(BaseModel):
    approved_at: Optional[datetime] = None
    expire_at: Optional[datetime] = None
    is_active: Optional[bool] = None


# OperatorProfile Schemas
class OperatorProfileRead(BaseModel):
    id: int
    operator_id: int
    rating: float
    total_reviews: int
    total_clients: int
    completed_sessions: int
    average_response_time: Optional[float]
    bio: Optional[str]
    experience_level: Optional[str]
    joined_as_operator_at: datetime
    last_active_at: Optional[datetime]

    class Config:
        from_attributes = True


class OperatorProfileCreate(BaseModel):
    operator_id: int
    bio: Optional[str] = None
    experience_level: Optional[str] = None


class OperatorProfileUpdate(BaseModel):
    rating: Optional[float] = None
    total_reviews: Optional[int] = None
    total_clients: Optional[int] = None
    completed_sessions: Optional[int] = None
    average_response_time: Optional[float] = None
    bio: Optional[str] = None
    experience_level: Optional[str] = None
    last_active_at: Optional[datetime] = None


# OperatorReview Schemas
class OperatorReviewRead(BaseModel):
    id: int
    operator_id: int
    client_id: int
    rating: int
    comment: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class OperatorReviewCreate(BaseModel):
    operator_id: int
    client_id: int
    rating: int
    comment: Optional[str] = None


class OperatorReviewUpdate(BaseModel):
    rating: Optional[int] = None
    comment: Optional[str] = None


# Payment Schemas
class TransactionRead(BaseModel):
    id: int
    user_id: int
    amount: float
    currency: str
    status: PaymentStatus
    payment_method: PaymentMethod
    transaction_id: str
    description: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True

class TransactionCreate(BaseModel):
    amount: float
    currency: str = "UZS"
    payment_method: PaymentMethod
    description: Optional[str] = None

class UserWalletRead(BaseModel):
    id: int
    user_id: int
    balance: float
    currency: str
    total_deposited: float
    total_spent: float

    class Config:
        from_attributes = True


# Chat Schemas
class ChatMessageRead(BaseModel):
    id: int
    ticket_id: int
    sender_id: int
    message_type: MessageType
    content: str
    file_url: Optional[str]
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True

class ChatMessageCreate(BaseModel):
    ticket_id: int
    message_type: MessageType = MessageType.text
    content: str
    file_url: Optional[str] = None

class SupportTicketRead(BaseModel):
    id: int
    user_id: int
    assigned_operator_id: Optional[int]
    title: str
    description: str
    category: str
    status: TicketStatus
    priority: TicketPriority
    created_at: datetime
    updated_at: datetime
    closed_at: Optional[datetime]
    operator_rating: Optional[int]

    class Config:
        from_attributes = True

class SupportTicketCreate(BaseModel):
    title: str
    description: str
    category: str = "general"
    priority: TicketPriority = TicketPriority.medium

class SupportTicketUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TicketStatus] = None
    priority: Optional[TicketPriority] = None
    assigned_operator_id: Optional[int] = None
    operator_rating: Optional[int] = None
    rating_comment: Optional[str] = None

class OperatorQueueRead(BaseModel):
    id: int
    operator_id: int
    active_tickets_count: int
    max_concurrent_tickets: int
    is_available: bool
    is_busy: bool
    estimated_wait_time: int
    average_response_time: float

    class Config:
        from_attributes = True
