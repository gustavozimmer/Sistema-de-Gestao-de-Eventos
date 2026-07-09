from pydantic import BaseModel, ConfigDict

class DashboardResponse(BaseModel):
    total_events: int
    total_participants: int
    total_enrollments: int
    average_rating: float
    most_popular_event: str
    
    model_config = ConfigDict(from_attributes=True)
