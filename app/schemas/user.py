from pydantic import BaseModel, EmailStr, ConfigDict
from models.user import UserRoles

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: UserRoles

class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: UserRoles
    active: bool
    model_config = ConfigDict(from_attributes=True)
