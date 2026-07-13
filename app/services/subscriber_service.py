from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.user import UserRoles
from app.repositories.review_repository import ReviewRepository
from app.repositories.event_repository import EventRepository 
from app.repositories.enrollment_repository import EnrollmentRepository

class SubscriberService:
    def __init__(self, db: Session):
        self.event_repo = EventRepository(db)
        self.enrollment_repo = EnrollmentRepository(db)

    def susbcribe_event(self, event_id: int, current_user):
        event = self.event_repo.get_by_id(id=event_id)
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
        
    def event_checkin(self, event_id, current_user):
        subscriber = self.enrollment_repo.get_subscriber(event_id=event_id, current_user=current_user)
        if not subscriber:
            raise HTTPException(status_code=403, detail="Usuário não inscrito nesse evento")
        if subscriber.is_checked_in:
            raise HTTPException(status_code=400, detail="Check-in já feito")
        subscriber.is_checked_in = True
    
        self.enrollment_repo.update(subscriber)

        return {"message": "Check-in feito com sucesso"}

    def list_event_participants(self, event_id: int, current_user):
        event = self.event_repo.get_by_id(id=event_id)
        if not event:
            raise HTTPException(status_code=404, detail="Evento não encontrado")
        if current_user.role != UserRoles.ADMIN and event.owner_id != current_user.id:
            raise HTTPException(status_code=403, detail="Você não tem autorização para ver os eventos desse participante")
        
        return self.enrollment_repo.get_participants(event_id=event_id)