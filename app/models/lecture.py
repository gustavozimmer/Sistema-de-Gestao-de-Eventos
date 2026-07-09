from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey
from app.core.database import Base
from datetime import datetime

class Lecture(Base):
    __tablename__="lectures"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column()
    description: Mapped[str | None] = mapped_column()
    start_time: Mapped[datetime] = mapped_column()
    duration_minutes: Mapped[int] = mapped_column()
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"))
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"))
    speaker_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
