from pydantic import BaseModel, EmailStr, ConfigDict, Field
from app.models.user import UserRoles

class UserBase(BaseModel):
    name: str = Field(min_length=2)
    email: EmailStr
    role: UserRoles

class UserCreate(UserBase):
    password: str = Field(min_length=8)

class UserResponse(UserBase):
    id: int
    active: bool
    model_config = ConfigDict(from_attributes=True)
