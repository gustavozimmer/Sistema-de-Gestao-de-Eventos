from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.auth import require_admin
from app.core.database import get_db
from app.models.room import Room
from app.schemas.room import RoomCreate, RoomResponse
from app.services.room_service import RoomService
from typing import List


room_router = APIRouter(prefix="/rooms", tags=["rooms"])

@room_router.post("/", response_model=RoomResponse)
def room_create(room: RoomCreate, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    service = RoomService(db)
    
    return service.room_create(room=room)


@room_router.get('/', response_model=List[RoomResponse])
def view_rooms(db: Session = Depends(get_db), current_user = Depends(require_admin)):
    service = RoomService(db)

    return service.view_rooms()
