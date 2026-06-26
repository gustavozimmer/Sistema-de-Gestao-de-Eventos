from fastapi import Depends, APIRouter, HTTPException
from fastapi.security import OAuth2PasswordRequestForm 
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import verify_password, create_access_token, oauth2_scheme   
from app.core.config import settings
from app.models.user import User
import jwt


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        jwt.decode()
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Credenciais inválidas")


auth_router = APIRouter(prefix="/auth", tags=["auth"])

@auth_router.post("/login")
def user_login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(form_data.username == User.email).first()
    
    if not user:
        raise HTTPException(status_code=401, detail="E-mail ou senha incorretos")
    
    if not verify_password(form_data.password, user.password):
        raise HTTPException(status_code=401, detail="E-mail ou senha incorretos")
    
    dic = {"sub": user.email}
    token = create_access_token(dic)

    return{
        "access_token": token,
        "token_type": "bearer"
    }
