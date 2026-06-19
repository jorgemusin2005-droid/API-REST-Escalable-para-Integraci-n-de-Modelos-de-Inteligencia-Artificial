from app.schemas.base import BaseSchema


class SentimentDistributionItem(BaseSchema):
    sentiment: str
    total: int
    avg_confidence: float


class CategoryAnalyticsItem(BaseSchema):
    category: str
    appearances: int
    avg_score: float


class MetricsResponse(BaseSchema):
    completed_jobs: int
    failed_jobs: int
    avg_processing_time_ms: float | None
