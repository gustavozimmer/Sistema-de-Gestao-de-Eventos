from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.schemas.event import EventCreate, EventUpdate
from app.models.event import Event
from app.models.user import UserRoles
from app.models.review import Review
from app.repositories.event_repository import EventRepository

class EventService:
    def __init__(self, db: Session):
        self.repo = EventRepository(db)
    
    def create_event(self, event: EventCreate, current_user):
        new_event = Event(**event.model_dump(), owner_id=current_user.id)
        self.repo.save(new_event)
        
        return new_event

    def list_events(self, skip: int, limit: int, location: str | None = None, keyword: str | None = None):
        list = self.repo.get_all(skip=skip, limit=limit, location=location, keyword=keyword)
        if not list:
            raise HTTPException(status_code=204, detail="Lista Vazia")
        return list
    
    def delete_event(self, event_id: int, current_user):
        event_delete = self.repo.get_event_by_id(event_id=event_id)
        if not event_delete:
            raise HTTPException(status_code=404, detail="Evento não existe")
        if not event_delete.owner_id == current_user.id:
            raise HTTPException(status_code=400, detail="Você pode apagar apenas os seus eventos")
        self.repo.delete(event_delete)

    def edit_event(self, event_id: int, current_user, event_data: EventUpdate):
        event = self.repo.get_event_by_id(event_id=event_id)
        if not event:
            raise HTTPException(status_code=404, detail="Evento não encontrado")
        if event.owner_id != current_user.id:
            raise HTTPException(status_code=403, detail="Você pode editar apenas os seus eventos")
        update_data = event_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(event, key, value)
        
        self.repo.update(event=event)

        return event
    
    def susbcribe_event(self, event_id: int, current_user):
        event = self.repo.get_event_by_id(event_id=event_id)
        if not event:
            raise HTTPException(status_code=404,detail="Evento não encontrado")
        subscriber = self.repo.get_subscriber(event_id=event_id, current_user=current_user)
        if subscriber:
            raise HTTPException(status_code=400, detail="Você já está incrito nesse evento")
        subscribers = self.repo.count_subscribers(event_id=event_id)
        if subscribers >= event.max_capacity:
            raise HTTPException(status_code=400, detail="Vagas esgotadas")
        self.repo.create_subscriber(event_id=event_id, current_user=current_user)
        
        return {"message": "Inscrição confirmada com sucesso!"}
    
    def event_checkin(self, event_id, current_user):
        subscriber = self.repo.get_subscriber(event_id=event_id, current_user=current_user)
        if not subscriber:
            raise HTTPException(status_code=403, detail="Usuário não inscrito nesse evento")
        if subscriber.is_checked_in:
            raise HTTPException(status_code=400, detail="Check-in já feito")
        subscriber.is_checked_in = True
       
        self.repo.update(subscriber)

        return {"message": "Check-in feito com sucesso"}
    
    def create_review(self, event_id: int, current_user, review_data):
        subscriber = self.repo.get_subscriber(event_id=event_id, current_user=current_user)
        if not subscriber:
            raise HTTPException(status_code=403, detail="Usuário não inscrito nesse evento")
        if not subscriber.is_checked_in:
            raise HTTPException(status_code=400, detail="Você não pode comentar antes do evento") 
        review = self.repo.review(event_id=event_id, current_user=current_user)
        if review:
            raise HTTPException(status_code=400, detail="Você já avaliou esse evento")
        review_create = Review(**review_data.model_dump(), user_id = subscriber.user_id, event_id=subscriber.event_id)

        self.repo.save(review_create)

        return review_create

    def list_event_participants(self, event_id: int, current_user):
        event = self.repo.get_event_by_id(event_id=event_id)
        if not event:
            raise HTTPException(status_code=404, detail="Evento não encontrado")
        if current_user.role != UserRoles.ADMIN and event.owner_id != current_user.id:
            raise HTTPException(status_code=403, detail="Você não tem autorização para ver os eventos desse participante")
        
        return self.repo.get_participants(event_id=event_id)