from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.user import UserResponse
from app.schemas.event import EventCreate, EventResponse, EventUpdate
from app.schemas.lecture import LectureCreate
from app.schemas.review import ReviewCreate, ReviewResponse
from app.models.event import Event
from app.models.user import User, UserRoles
from app.models.enrollment import Enrollment
from app.models.lecture import Lecture
from app.models.review import Review
from app.api.auth import require_admin, get_current_user
from app.services.websocket import manager
from datetime import timedelta, timezone
import json

event_router = APIRouter(prefix="/events", tags=["events"])


@event_router.post("/",response_model=EventResponse)
def EventCreater(event: EventCreate, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    db_event = Event(**event.model_dump(), owner_id = current_user.id)
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event

@event_router.get("/", response_model=list[EventResponse])
def list_events(db: Session = Depends(get_db), current_user = Depends(get_current_user), skip: int = 0, limit: int = 10, location: str | None = None, keyword: str | None = None):
    query = db.query(Event)
    if location:
        query = query.filter(Event.location.ilike(f"%{location}%"))
    if keyword:
        query = query.filter(Event.title.ilike(f"%{keyword}%"))
    events = query.offset(skip).limit(limit).all()

    return events
    


@event_router.delete('/{event_id}', status_code=204)
def delete_event(event_id: int, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    db_event = db.query(Event).filter(Event.id == event_id).first()
    if not db_event:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    if db_event.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Você pode apagar apenas os seus eventos")
    db.delete(db_event)
    db.commit()


@event_router.put('/{event_id}', response_model=EventResponse)
def edit_event(event_data: EventUpdate, event_id: int, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    db_event = db.query(Event).filter(Event.id == event_id).first()
    if not db_event:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    if db_event.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Você pode editar apenas os seus eventos")
    update_data = event_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_event, key, value)

    db.commit()
    db.refresh(db_event)

    return db_event


@event_router.post('/{event_id}/enroll', status_code=201)
def subscribe_event(event_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    db_event = db.query(Event).filter(Event.id == event_id).first()
    if not db_event:
        raise HTTPException(status_code=404,detail="Evento não encontrado")
    is_subscriber = db.query(Enrollment).filter(Enrollment.user_id == current_user.id, Enrollment.event_id == event_id).first()
    if is_subscriber:
        raise HTTPException(status_code=400, detail="Você já está incrito nesse evento")
    subscribers = db.query(Enrollment).filter(Enrollment.event_id == event_id).count()
    if subscribers >= db_event.max_capacity:
        raise HTTPException(status_code=400, detail="Vagas esgotadas")
    new_subscriber = Enrollment(user_id=current_user.id, event_id=event_id)
    db.add(new_subscriber)
    db.commit()

    return{"message": "Inscrição confirmada com sucesso!"}
    

@event_router.post('/{event_id}/checkin', status_code=200)
def event_checkin(event_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    is_subscriber = db.query(Enrollment).filter(Enrollment.user_id == current_user.id, Enrollment.event_id == event_id).first()
    if not is_subscriber:
        raise HTTPException(status_code=403, detail="Usuário não inscrito nesse evento")
    if is_subscriber.is_checked_in:
        raise HTTPException(status_code=400, detail="Check-in já feito")
    is_subscriber.is_checked_in = True
    db.commit()
    return {"message": "Check-in feito com sucesso"}


@event_router.get('/{event_id}/participants', response_model=list[UserResponse])
def list_event_participants(event_id: int, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    if current_user.role != UserRoles.ADMIN and event.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Você não tem autorização para ver os eventos desse participante")
    participants = db.query(User).join(Enrollment, User.id == Enrollment.user_id).filter(Enrollment.event_id == event_id).all()

    return participants
    

@event_router.post('/{event_id}/lectures', status_code=201)
async def create_lecture(event_id: int, lecture: LectureCreate, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    if current_user.role != UserRoles.ADMIN and event.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Você não tem autorização para ver os eventos desse participante")
    new_end_time = (lecture.start_time + timedelta(minutes=lecture.duration_minutes)).replace(tzinfo=timezone.utc)
    existing_lectures = db.query(Lecture).filter(Lecture.room_id == lecture.room_id).all()
    for existing in existing_lectures:
        existing_end = (existing.start_time + timedelta(minutes=existing.duration_minutes)).replace(tzinfo=timezone.utc)
        if lecture.start_time < existing_end and new_end_time > (existing.start_time).replace(tzinfo=timezone.utc):
            raise HTTPException(status_code=400, detail="Horários conflitantes nessa sala")
    
    new_lecture = Lecture(**lecture.model_dump(), event_id=event_id)
    db.add(new_lecture)
    db.commit()
    db.refresh(new_lecture)
    notification_payload = {
        "type": "NEW_LECTURE",
        "message": f"Nova palestra imperdível cadastrada: {new_lecture.title}!",
        "data": {
            "lecture_id": new_lecture.id,
            "title": new_lecture.title,
            "event_id": new_lecture.event_id,
            "room_id": new_lecture.room_id,
            "start_time": new_lecture.start_time.isoformat() 
        }
    }
    await manager.broadcost(json.dumps(notification_payload))

    return new_lecture


@event_router.post('/{event_id}/reviews', response_model=ReviewResponse)
def create_review(event_id: int, review: ReviewCreate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    is_subscriber = db.query(Enrollment).filter(Enrollment.user_id == current_user.id, Enrollment.event_id == event_id).first()
    if not is_subscriber:
        raise HTTPException(status_code=403, detail="Usuário não inscrito nesse evento")
    if not is_subscriber.is_checked_in:
        raise HTTPException(status_code=400, detail="Você não pode comentar antes do evento")
    review_exist = db.query(Review).filter(Review.user_id == current_user.id, Review.event_id == event_id).first()
    if review_exist:
        raise HTTPException(status_code=400, detail="Você já avaliou esse evento")
    review_create = Review(**review.model_dump(), user_id = is_subscriber.user_id, event_id=is_subscriber.event_id)
    db.add(review_create)
    db.commit()
    db.refresh(review_create)

    return review_create
    