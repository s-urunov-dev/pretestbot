from datetime import datetime
from typing import Optional, List, TYPE_CHECKING

from sqlmodel import Field, Relationship

from bot.database.base import BaseORM

if TYPE_CHECKING:
    from bot.database.models.user import User


class OperatorProfile(BaseORM, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    operator_id: int = Field(foreign_key="user.id", unique=True, index=True)
    operator: "User" = Relationship(back_populates="operator_profile")

    rating: float = Field(default=0.0, description="Operatorning o'rtacha reytingi (1–5)")
    total_reviews: int = Field(default=0, description="Nechta mijoz reyting bergan")
    total_clients: int = Field(default=0, description="Umumiy mijozlar soni (feedback bergan)")
    completed_sessions: int = Field(default=0, description="Yakunlangan xizmatlar soni")
    average_response_time: Optional[float] = Field(default=None, description="O'rtacha javob vaqti (sekundlarda)")

    bio: Optional[str] = None
    experience_level: Optional[str] = Field(default=None, description="Masalan: junior, middle, senior")
    joined_as_operator_at: datetime = Field(default_factory=datetime.utcnow)
    last_active_at: Optional[datetime] = None

    reviews: List["OperatorReview"] = Relationship(back_populates="operator")


class OperatorReview(BaseORM, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    operator_id: int = Field(foreign_key="operatorprofile.id", index=True)
    operator: "OperatorProfile" = Relationship(back_populates="reviews")

    client_id: int = Field(foreign_key="user.id", index=True)
    client: "User" = Relationship(back_populates="given_reviews")

    rating: int = Field(ge=1, le=5, description="1 dan 5 gacha baho")
    comment: Optional[str] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
