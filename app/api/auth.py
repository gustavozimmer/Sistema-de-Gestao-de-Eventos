from fastapi import Depends, APIRouter, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from core.database import get_db
from core.security import verify_password, create_access_token
from models.user import User

auth_router = APIRouter(prefix="/auth", tags=["auth"])

@auth_router.post("/login")
def user_login(form_data: OAuth2PasswordRequestForm = Depends()):
    

