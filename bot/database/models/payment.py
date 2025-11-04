"""Payment and transaction models"""
from enum import Enum
from datetime import datetime
from typing import Optional, TYPE_CHECKING
from sqlmodel import Field, Relationship, JSON
from sqlalchemy import Column

from bot.database.base import BaseORM

if TYPE_CHECKING:
    from bot.database.models.user import User

class PaymentStatus(str, Enum):
    pending = "pending"
    processing = "processing"
    completed = "completed"
    failed = "failed"
    cancelled = "cancelled"
    refunded = "refunded"

class PaymentMethod(str, Enum):
    card = "card"
    mobile_money = "mobile_money"
    bank_transfer = "bank_transfer"
    wallet = "wallet"

class Transaction(BaseORM, table=True):
    """Payment transaction model"""
    id: Optional[int] = Field(default=None, primary_key=True)

    user_id: int = Field(foreign_key="user.id", index=True)
    user: "User" = Relationship(back_populates="transactions")

    amount: float = Field(gt=0)
    currency: str = Field(default="UZS")
    status: PaymentStatus = Field(default=PaymentStatus.pending)
    payment_method: PaymentMethod

    transaction_id: str = Field(unique=True, index=True)
    description: Optional[str] = None
    payment_metadata: Optional[dict] = Field(default=None, sa_column=Column(JSON))

    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    failed_at: Optional[datetime] = None

    retry_count: int = Field(default=0)
    last_error: Optional[str] = None

class UserWallet(BaseORM, table=True):
    """User wallet balance model"""
    id: Optional[int] = Field(default=None, primary_key=True)

    user_id: int = Field(foreign_key="user.id", unique=True, index=True)
    user: "User" = Relationship(back_populates="wallet")

    balance: float = Field(default=0.0, ge=0)
    currency: str = Field(default="UZS")

    total_deposited: float = Field(default=0.0)
    total_spent: float = Field(default=0.0)

    updated_at: datetime = Field(default_factory=datetime.utcnow)

class Refund(BaseORM, table=True):
    """Refund model"""
    id: Optional[int] = Field(default=None, primary_key=True)

    transaction_id: int = Field(foreign_key="transaction.id", index=True)
    
    refund_amount: float = Field(gt=0)
    reason: str
    status: PaymentStatus = Field(default=PaymentStatus.pending)
    
    requested_at: datetime = Field(default_factory=datetime.utcnow)
    processed_at: Optional[datetime] = None
