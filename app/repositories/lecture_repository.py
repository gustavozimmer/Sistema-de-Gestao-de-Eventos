from sqlalchemy.orm import Session 
from app.models.lecture import Lecture
from app.repositories.base_repository import BaseRepository


class LectureRepository(BaseRepository[Lecture]):
    def __init__(self, db: Session):
        super().__init__(model=Lecture, db=db)
    
    def get_lectures_by_room(self, room_id: id):
        return self.db.query(Lecture).filter(Lecture.room_id == room_id).all()
    