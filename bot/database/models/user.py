from enum import Enum
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime
from sqlmodel import Field, Relationship

from bot.database.base import BaseORM

if TYPE_CHECKING:
    from bot.database.models.channel import ChannelAccess
    from bot.database.models.operator import OperatorProfile, OperatorReview
    from bot.database.models.payment import Transaction, UserWallet
    from bot.database.models.chat import ChatMessage, SupportTicket


class UserType(str, Enum):
    user = "user"
    admin = "admin"
    operator = "operator"
    grand = "grand"


class User(BaseORM, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    telegram_id: int = Field(index=True, unique=True)
    username: Optional[str] = Field(None, index=True, unique=True)
    password_hash: Optional[str] = None
    full_name: Optional[str] = None
    language_code: Optional[str] = None
    language: str = Field(default="uz")
    phone_number: Optional[str] = None
    source: Optional[str] = None
    type: UserType = Field(default=UserType.user, description="User role")
    is_registered: bool = Field(default=False)
    is_active: bool = Field(default=True)
    joined_at: datetime = Field(default_factory=datetime.utcnow)

    accesses: List["ChannelAccess"] = Relationship(back_populates="user")
    operator_profile: Optional["OperatorProfile"] = Relationship(back_populates="operator")
    given_reviews: List["OperatorReview"] = Relationship(back_populates="client")
    transactions: List["Transaction"] = Relationship(back_populates="user")
    wallet: Optional["UserWallet"] = Relationship(back_populates="user")
    sent_messages: List["ChatMessage"] = Relationship(back_populates="sender")
    support_tickets: List["SupportTicket"] = Relationship(back_populates="user")
