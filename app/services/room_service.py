from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.user import UserRoles
from app.models.room import Room
from app.schemas.room import RoomCreate
from app.repositories.review_repository import ReviewRepository
from app.repositories.room_repository import RoomRepository
from app.repositories.event_repository import EventRepository 
from app.repositories.enrollment_repository import EnrollmentRepository

class RoomService:
    def __init__(self, db: Session):
        self.room_repo = RoomRepository(db)

    
    def room_create(self, room: RoomCreate):
        room_check = self.room_repo.room_check(room=room)
        if room_check:
            raise HTTPException(status_code=400, detail="Sala com esse nome já cadastrada")
        create_room = Room(**room.model_dump())
        self.room_repo.save(create_room)            

        return create_room
    
    def view_rooms(self):
        rooms = self.room_repo.get_all()
        if not rooms:
            raise HTTPException(status_code=400, detail="Não há salas cadastradas")
        
        return rooms