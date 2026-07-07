from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime

class LectureBase(BaseModel):
    title: str = Field(min_length=2)
    description: str | None
    start_time: datetime
    duration_minutes: int
    room_id: int
    speaker_id: int


class LectureCreate(LectureBase):
    pass


class LectureResponse(LectureBase):
    id: int
    event_id: int
    model_config = ConfigDict(from_attributes=True)
