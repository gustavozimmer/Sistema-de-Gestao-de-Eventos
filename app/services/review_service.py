from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.review import Review
from app.repositories.review_repository import ReviewRepository
from app.repositories.enrollment_repository import EnrollmentRepository

class ReviewService:
    def __init__(self, db: Session):
        self.review_repo = ReviewRepository(db)
        self.enrollment_repo = EnrollmentRepository(db)

    def create_review(self, event_id: int, review_data, current_user):
        is_subscriber = self.enrollment_repo.get_subscriber(event_id, current_user)
        if not is_subscriber:
            raise HTTPException(status_code=403, detail="Usuário não inscrito nesse evento")
            
        if not is_subscriber.is_checked_in:
            raise HTTPException(status_code=400, detail="Você não pode comentar antes do evento")

        review_exist = self.review_repo.review(event_id, current_user)
        if review_exist:
            raise HTTPException(status_code=400, detail="Você já avaliou este evento")

        new_review = Review(**review_data.model_dump(), user_id=current_user.id, event_id=event_id)
        
        return self.review_repo.save(new_review)
        