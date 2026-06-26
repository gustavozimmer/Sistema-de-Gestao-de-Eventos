from fastapi import Depends, APIRouter, HTTPException
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import verify_password, create_access_token
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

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
    

    