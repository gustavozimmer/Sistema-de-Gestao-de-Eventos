from sqlalchemy.orm import Session 
from app.models.lecture import Lecture
from app.models.event import Event

class LectureRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_event_by_id(self, event_id: int):
        return self.db.query(Event).filter(Event.id == event_id).first()
    
    def get_lectures_by_room(self, room_id: id):
        return self.db.query(Lecture).filter(Lecture.room_id == room_id).all()
    
    def save(self, lecture: Lecture):
        self.db.add(lecture)
        self.db.commit()
        self.db.refresh(lecture)
        return lecture
    