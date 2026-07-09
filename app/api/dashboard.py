from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.auth import require_admin
from app.models.event import Event
from app.models.user import User
from app.models.review import Review
from app.schemas.dashboard import DashboardResponse

dashboard_router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@dashboard_router.get('/', response_model=DashboardResponse)
def view_dashboard(db: Session = Depends(get_db), current_user = Depends(require_admin)):
    total_events = db.query(func.count(Event.id)).scalar()
    total_participants = db.query(func.count(User.id)).scalar()
    total_subscribers = db.query(func.count()).scalar()
    review_average = round(db.query(func.avg(Review.rating)).scalar(), 1)
    
