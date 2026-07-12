from sqlalchemy.orm import Session 
from app.models.event import Event
from app.models.enrollment import Enrollment
from app.models.review import  Review
from app.models.user import User

class EventRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def save(self, event: Event):
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        return event
    
    def delete(self, event: Event):
        self.db.delete(event)
        self.db.commit()

        return
    
    def update(self, event: Event):
        self.db.commit()
        self.db.refresh(event)

        return
    
    def get_all(self, skip: int = 0, limit: int = 10, location: str | None = None, keyword: str | None = None):
        query = self.db.query(Event)
        if location:
            query = query.filter(Event.location.ilike(f"%{location}%"))
        if keyword:
            query = query.filter(Event.title.ilike(f"%{keyword}%"))
        
        return query.offset(skip).limit(limit).all()
    
    def get_event_by_id(self, event_id: int):
        return self.db.query(Event).filter(Event.id == event_id).first()
    
    def get_subscriber(self, event_id: int, current_user):
        return self.db.query(Enrollment).filter(Enrollment.user_id == current_user.id, Enrollment.event_id == event_id).first()
    
    def count_subscribers(self, event_id: int):
        return self.db.query(Enrollment).filter(Enrollment.event_id == event_id).count()

    def create_subscriber(self, event_id, current_user):
        new_subscriber = Enrollment(user_id=current_user.id, event_id=event_id)
        self.db.add(new_subscriber)
        self.db.commit()

        return
    
    def review(self, event_id: int, current_user):
        return self.db.query(Review).filter(Review.user_id == current_user.id, Review.event_id == event_id).first()
    
    def get_participants(self, event_id: int):
        return self.db.query(User).join(Enrollment, User.id == Enrollment.user_id).filter(Enrollment.event_id == event_id).all()
    