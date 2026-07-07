from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, ForeignKey
from app.core.database import Base

class Enrollment(Base):
    __tablename__ = "enrollments"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))  
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"))
    is_checked_in: Mapped[bool] = mapped_column(default=False)
