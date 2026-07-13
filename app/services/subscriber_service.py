from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.review import Review
from app.repositories.review_repository import ReviewRepository
from app.repositories.event_repository import EventRepository 
from app.repositories.enrollment_repository import EnrollmentRepository

class SubscriberService:
    def __init__(self, db: Session):
        self.event_repo = EventRepository(db)
        self.enrollment_repo = EnrollmentRepository(db)

    def susbcribe_event(self, event_id: int, current_user):
        event = self.enrollment_repo.get_by_id(id=event_id)
        print(event)
        if not event:
            raise HTTPException(status_code=404,detail="Evento não encontrado")
        subscriber = self.enrollment_repo.get_subscriber(event_id=event_id, current_user=current_user)
        if subscriber:
            raise HTTPException(status_code=400, detail="Você já está incrito nesse evento")
        subscribers = self.enrollment_repo.count_subscribers(event_id=event_id)
        if subscribers >= event.max_capacity:
            raise HTTPException(status_code=400, detail="Vagas esgotadas")
        self.enrollment_repo.create_subscriber(event_id=event_id, current_user=current_user)
        
        return {"message": "Inscrição confirmada com sucesso!"}
        