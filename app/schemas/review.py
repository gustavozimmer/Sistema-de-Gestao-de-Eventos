from pydantic import BaseModel, ConfigDict, Field

class ReviewCreate(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: str | None


class ReviewResponse(BaseModel):
    id: int
    user_id: int
    event_id: int

    model_config = ConfigDict(from_attributes=True)