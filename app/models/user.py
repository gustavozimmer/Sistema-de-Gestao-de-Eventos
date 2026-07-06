from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String
from app.core.database import Base    
from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .event import Event

class UserRoles(str, Enum):
    ADMIN = "admin"
    ORGANIZER = "organizer"
    PARTICIPANT = "participant"
    SPEAKER = "speaker"


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50))
    email: Mapped[str] = mapped_column(String(50), unique=True)
    password: Mapped[str] = mapped_column()
    active: Mapped[bool] = mapped_column(default=True)
    role: Mapped[UserRoles] = mapped_column()
    event: Mapped[list["Event"]] = relationship(back_populates="owner")
            