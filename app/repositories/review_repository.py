from sqlalchemy.orm import Session 
from app.models.review import Review
from app.repositories.base_repository import BaseRepository

class ReviewRepository(BaseRepository[Review]):
    def __init__(self, db: Session):
        super().__init__(model=Review, db=db)
    
    def review(self, event_id: int, current_user):
            return self.db.query(Review).filter(Review.user_id == current_user.id, Review.event_id == event_id).first()
    