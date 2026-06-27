from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_password_hash
from app.schemas.user import UserCreate, UserResponse
from app.models.user import User
from app.core.security import oauth2_scheme
from app.api.auth import get_current_user

user_router = APIRouter(prefix="/users", tags=["users"])

@user_router.post("/", response_model=UserResponse)
def create_user(user_in: UserCreate, db: Session = Depends(get_db)):
    check_email = db.query(User).filter(user_in.email == User.email).first()
    if check_email:
        raise HTTPException(status_code=400, detail="E-mail já cadastrado")

    password_hash = get_password_hash(user_in.password)
    new_user = User(name=user_in.name, email=user_in.email, password=password_hash, role=user_in.role)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@user_router.get("/me", response_model=UserResponse)
def get_my_profile(current_user = Depends(get_current_user)):
    return current_user

