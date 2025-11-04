from datetime import datetime
from typing import Optional, TYPE_CHECKING

from sqlmodel import Field, Relationship

from bot.database.base import BaseORM

if TYPE_CHECKING:
    from bot.database.models.user import User


class ChannelAccess(BaseORM, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    requested_at: datetime = Field(default_factory=datetime.now)
    approved_at: datetime | None = None
    expire_at: datetime | None = None
    is_active: bool = Field(default=False)

    user: Optional["User"] = Relationship(back_populates="accesses")
