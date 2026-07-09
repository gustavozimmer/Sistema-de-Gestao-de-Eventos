from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String ,ForeignKey
from app.core.database import Base

class Review(Base):
    __tablename__="reviews"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    rating: Mapped[int] = mapped_column()
    comment: Mapped[str] = mapped_column(String(500))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"))
    