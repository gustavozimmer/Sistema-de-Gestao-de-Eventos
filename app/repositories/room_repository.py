from sqlalchemy.orm import Session 
from app.models.room import Room
from app.schemas.room import RoomCreate
from app.repositories.base_repository import BaseRepository

class RoomRepository(BaseRepository[Room]):
    def __init__(self, db: Session):
        super().__init__(model=Room, db=db)
    
    def room_check(self, room: RoomCreate):
        return self.db.query(Room).filter(Room.name == room.name).first()

    def get_all(self):
        return self.db.query(Room).all()        