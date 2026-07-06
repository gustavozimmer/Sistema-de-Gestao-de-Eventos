from pydantic import BaseModel, ConfigDict
from datetime import datetime

class EventBase(BaseModel):
    title: str
    description: str | None
    date: datetime
    location: str
    max_capacity: int

class EventCreate(EventBase):
    pass


class EventResponse(EventBase):
    id: int
    owner_id: int
    model_config = ConfigDict(from_attributes=True)

class EventUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    date: datetime | None = None
    location: str | None = None
    max_capacity: int | None = None