from sqlalchemy.orm import Session 
from app.models.event import Event
from app.repositories.base_repository import BaseRepository

class EventRepository(BaseRepository[Event]):
    def __init__(self, db: Session):
        super().__init__(model=Event, db=db)
    
    def get_all_with_filters(self, skip: int = 0, limit: int = 10, location: str | None = None, keyword: str | None = None):
        query = self.db.query(Event)
        if location:
            query = query.filter(Event.location.ilike(f"%{location}%"))
        if keyword:
            query = query.filter(Event.title.ilike(f"%{keyword}%"))
        
        return query.offset(skip).limit(limit).all()