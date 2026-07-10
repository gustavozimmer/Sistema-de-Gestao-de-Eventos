from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.auth import require_admin
from app.core.database import get_db
from app.models.room import Room
from app.schemas.room import RoomCreate, RoomResponse


room_router = APIRouter(prefix="/rooms", tags=["rooms"])

@room_router.post("/", response_model=RoomResponse)
def room_create(room: RoomCreate, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    room_check = db.query(Room).filter(Room.name == room.name).first()
    if room_check:
        raise HTTPException(status_code=400, detail="Sala com esse nome já cadastrada")
    create_room = Room(**room.model_dump())
    db.add(create_room)
    db.commit()
    db.refresh(create_room)

    return create_room


@room_router.get('/', response_model=RoomResponse)
def view_rooms(db: Session = Depends(get_db), current_user = Depends(require_admin)):
    rooms = db.query(Room).all()
    if not rooms:
        raise HTTPException(status_code=400, detail="Não há salas cadastradas")

    return rooms
