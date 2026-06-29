from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.event import EventCreate, EventResponse
from app.models.event import Event
from auth import require_admin

event_router = APIRouter(prefix="/events", tags=["events"])


@event_router.post("/",response_model=EventResponse)
def EventCreater(event: EventCreate, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    
