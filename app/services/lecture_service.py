from sqlalchemy.orm import Session
from fastapi import HTTPException
from datetime import timedelta, timezone
import json

from app.repositories.lecture_repository import LectureRepository
from app.repositories.event_repository import EventRepository
from app.models.lecture import Lecture
from app.models.user import UserRoles
from app.schemas.lecture import LectureCreate
from app.services.websocket import manager

class LectureService:
    def __init__(self, db: Session):
        self.repo = LectureRepository(db)
        self.repo_event = EventRepository(db)
    async def create_lecture(self, event_id: int, lecture_data: LectureCreate, current_user):
        event = self.repo_event.get_by_id(event_id)
        print(event)
        if not event:
            raise HTTPException(status_code=404, detail="Evento não encontrado")
        if current_user.role != UserRoles.ADMIN and event.owner_id != current_user.id:
            raise HTTPException(status_code=403, detail="Você não tem autorização para gerenciar as palestras desse evento")
        new_end_time = (lecture_data.start_time + timedelta(minutes=lecture_data.duration_minutes)).replace(tzinfo=timezone.utc)
        existing_lectures = self.repo.get_lectures_by_room(lecture_data.room_id)
        for existing in existing_lectures:
            existing_end = (existing.start_time + timedelta(minutes=existing.duration_minutes)).replace(tzinfo=timezone.utc)
            if lecture_data.start_time < existing_end and new_end_time > (existing.start_time).replace(tzinfo=timezone.utc):
                raise HTTPException(status_code=400, detail="Horários conflitantes nessa sala")
        new_lecture = Lecture(**lecture_data.model_dump(), event_id=event_id)
        saved_lecture = self.repo.save(new_lecture)
        notification_payload = {
            "type": "NEW_LECTURE",
            "message": f"Nova palestra imperdível cadastrada: {saved_lecture.title}!",
            "data": {
                "lecture_id": saved_lecture.id,
                "title": saved_lecture.title,
                "event_id": saved_lecture.event_id,
                "room_id": saved_lecture.room_id,
                "start_time": saved_lecture.start_time.isoformat() 
            }
        }
        await manager.broadcost(json.dumps(notification_payload))

        return saved_lecture