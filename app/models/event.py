from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, ForeignKey
from app.core.database import Base
from datetime import datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .user import User 



class Event(Base):
    __tablename__ = "events"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str | None] = mapped_column()
    date: Mapped[datetime] = mapped_column()
    location: Mapped[str] = mapped_column()
    max_capacity: Mapped[int] = mapped_column()
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))  
    owner: Mapped["User"] = relationship(back_populates="event")
 