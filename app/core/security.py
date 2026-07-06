from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext
from app.core.config import settings
import jwt
from datetime import datetime, timezone, timedelta

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str):
    password_hash = pwd_context.hash(password)
    return password_hash

def verify_password(plain_password: str, hashed_password: str):
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict):
    data_copy = data.copy()
    time_expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    data_copy["exp"] = time_expire
    encoded_jwt = jwt.encode(data_copy, settings.secret_key, settings.algorithm)
    
    return encoded_jwt
