from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.user import UserResponse
from app.schemas.event import EventCreate, EventResponse, EventUpdate
from app.schemas.lecture import LectureCreate
from app.schemas.review import ReviewCreate, ReviewResponse
from app.api.auth import require_admin, get_current_user
from app.services.lecture_service import LectureService
from app.services.event_service import EventService
from app.services.review_service import ReviewService
from app.services.subscriber_service import SubscriberService

event_router = APIRouter(prefix="/events", tags=["events"])


@event_router.post("/",response_model=EventResponse)
def event_create(event: EventCreate, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    service = EventService(db)
    new_event = service.create_event(event=event, current_user=current_user)

    return new_event


@event_router.get("/", response_model=list[EventResponse])
def list_events(db: Session = Depends(get_db), current_user = Depends(get_current_user), skip: int = 0, limit: int = 10, location: str | None = None, keyword: str | None = None):
    service = EventService(db)
    event_list = service.list_events(skip=skip, limit=limit, location=location, keyword=keyword)

    return event_list
    

@event_router.delete('/{event_id}', status_code=204)
def delete_event(event_id: int, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    service = EventService(db)
    service.delete_event(event_id=event_id, current_user=current_user)
    

@event_router.put('/{event_id}', response_model=EventResponse)
def edit_event(event_data: EventUpdate, event_id: int, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    service = EventService(db)
    event = service.edit_event(event_id=event_id, current_user=current_user, event_data=event_data)

    return event


@event_router.post('/{event_id}/enroll', status_code=201)
def subscribe_event(event_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    service = SubscriberService(db)
    
    return service.susbcribe_event(event_id=event_id, current_user=current_user)
    

@event_router.post('/{event_id}/checkin', status_code=200)
def event_checkin(event_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    service = EventService(db)
    checkin = service.event_checkin(event_id=event_id, current_user=current_user)
    
    return checkin


@event_router.get('/{event_id}/participants', response_model=list[UserResponse])
def list_event_participants(event_id: int, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    service = EventService(db)
    participants = service.list_event_participants(event_id=event_id, current_user=current_user)

    return participants
    

@event_router.post('/{event_id}/lectures', status_code=201)
async def create_lecture(event_id: int, lecture: LectureCreate, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    service = LectureService(db)
    new_lecture = await service.create_lecture(event_id=event_id, lecture_data=lecture, current_user=current_user)
    return new_lecture


@event_router.post('/{event_id}/reviews', response_model=ReviewResponse)
def create_review(event_id: int, review: ReviewCreate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    service = ReviewService(db)
    return service.create_review(event_id, review, current_user)
    