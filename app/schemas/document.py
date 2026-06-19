import uuid
from datetime import datetime
from typing import Annotated, Any

from pydantic import ConfigDict, Field, StringConstraints

from app.schemas.base import BaseSchema

NonEmptyText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class DocumentBase(BaseSchema):
    title: NonEmptyText | None = Field(default=None, max_length=255)
    content: NonEmptyText
    language: str | None = Field(default=None, max_length=10)
    source: str | None = Field(default=None, max_length=100)
    metadata: dict[str, Any] | None = None


class DocumentCreate(DocumentBase):
    pass


class DocumentResponse(DocumentBase):
    id: uuid.UUID
    project_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    metadata: dict[str, Any] | None = Field(
        default=None,
        validation_alias="metadata_",
    )

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
