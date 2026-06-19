import uuid
from datetime import datetime
from typing import Annotated

from pydantic import ConfigDict, Field, StringConstraints

from app.schemas.base import BaseSchema

ProjectName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class ProjectBase(BaseSchema):
    name: ProjectName = Field(max_length=255)
    description: str | None = None


class ProjectCreate(ProjectBase):
    pass


class ProjectResponse(ProjectBase):
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
