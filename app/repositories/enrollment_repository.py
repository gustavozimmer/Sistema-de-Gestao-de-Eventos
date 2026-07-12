from sqlalchemy.orm import Session 
from app.models.enrollment import Enrollment
from app.models.user import User
from app.repositories.base_repository import BaseRepository


class EnrollmentRepository(BaseRepository[Enrollment]):
    def __init__(self, db: Session):
        super().__init__(model=Enrollment, db=db)
        
    def get_participants(self, event_id: int):
        return self.db.query(User).join(Enrollment, User.id == Enrollment.user_id).filter(Enrollment.event_id == event_id).all()

    def get_subscriber(self, event_id: int, current_user):
        return self.db.query(Enrollment).filter(Enrollment.user_id == current_user.id, Enrollment.event_id == event_id).first()
    
    def count_subscribers(self, event_id: int):
        return self.db.query(Enrollment).filter(Enrollment.event_id == event_id).count()

    def create_subscriber(self, event_id, current_user):
        new_subscriber = Enrollment(user_id=current_user.id, event_id=event_id)
        
        self.save(new_subscriber)
        