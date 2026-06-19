import uuid
from datetime import datetime

from pydantic import ConfigDict, EmailStr, Field

from app.schemas.base import BaseSchema


class UserBase(BaseSchema):
    email: EmailStr
    full_name: str | None = Field(default=None, max_length=255)


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128)


class UserResponse(UserBase):
    id: uuid.UUID
    created_at: datetime
    role: str

    model_config = ConfigDict(from_attributes=True)
