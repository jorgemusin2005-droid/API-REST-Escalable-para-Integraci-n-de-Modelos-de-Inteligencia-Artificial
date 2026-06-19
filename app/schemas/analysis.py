import uuid
from datetime import datetime

from pydantic import ConfigDict

from app.schemas.base import BaseSchema


class AnalysisCategoryResponse(BaseSchema):
    category: str
    score: float

    model_config = ConfigDict(from_attributes=True)


class AnalysisResultResponse(BaseSchema):
    id: uuid.UUID
    sentiment: str
    confidence: float
    summary: str
    categories: list[AnalysisCategoryResponse]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AnalysisJobResponse(BaseSchema):
    id: uuid.UUID
    document_id: uuid.UUID
    requested_by: uuid.UUID
    status: str
    started_at: datetime | None
    finished_at: datetime | None
    result: AnalysisResultResponse
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
