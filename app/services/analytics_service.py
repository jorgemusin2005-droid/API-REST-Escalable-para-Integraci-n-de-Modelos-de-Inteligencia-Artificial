import uuid

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.analytics import (
    CategoryAnalyticsItem,
    MetricsResponse,
    SentimentDistributionItem,
)


def get_sentiment_distribution(
    db: Session,
    *,
    project_id: uuid.UUID,
    user_id: uuid.UUID,
) -> list[SentimentDistributionItem]:
    query = text(
        """
        SELECT
            ar.sentiment,
            COUNT(*)::int AS total,
            ROUND(AVG(ar.confidence), 4)::float AS avg_confidence
        FROM analysis_results ar
        JOIN analysis_jobs aj ON aj.id = ar.analysis_job_id
        JOIN documents d ON d.id = aj.document_id
        JOIN projects p ON p.id = d.project_id
        WHERE p.id = :project_id
          AND p.user_id = :user_id
        GROUP BY ar.sentiment
        ORDER BY total DESC, ar.sentiment ASC
        """
    )
    rows = db.execute(
        query,
        {
            "project_id": project_id,
            "user_id": user_id,
        },
    ).mappings()

    return [SentimentDistributionItem.model_validate(row) for row in rows]


def get_category_analytics(
    db: Session,
    *,
    project_id: uuid.UUID,
    user_id: uuid.UUID,
    limit: int = 10,
) -> list[CategoryAnalyticsItem]:
    query = text(
        """
        SELECT
            ac.category,
            COUNT(*)::int AS appearances,
            ROUND(AVG(ac.score), 4)::float AS avg_score
        FROM analysis_categories ac
        JOIN analysis_results ar ON ar.id = ac.analysis_result_id
        JOIN analysis_jobs aj ON aj.id = ar.analysis_job_id
        JOIN documents d ON d.id = aj.document_id
        JOIN projects p ON p.id = d.project_id
        WHERE p.id = :project_id
          AND p.user_id = :user_id
        GROUP BY ac.category
        ORDER BY appearances DESC, avg_score DESC, ac.category ASC
        LIMIT :limit
        """
    )
    rows = db.execute(
        query,
        {
            "project_id": project_id,
            "user_id": user_id,
            "limit": limit,
        },
    ).mappings()

    return [CategoryAnalyticsItem.model_validate(row) for row in rows]


def get_analysis_metrics(db: Session) -> MetricsResponse:
    query = text(
        """
        SELECT
            COUNT(*) FILTER (WHERE status = 'completed')::int AS completed_jobs,
            COUNT(*) FILTER (WHERE status = 'failed')::int AS failed_jobs,
            ROUND(
                AVG(
                    EXTRACT(EPOCH FROM (finished_at - started_at)) * 1000
                ) FILTER (
                    WHERE status = 'completed'
                      AND started_at IS NOT NULL
                      AND finished_at IS NOT NULL
                ),
                2
            )::float AS avg_processing_time_ms
        FROM analysis_jobs
        """
    )
    row = db.execute(query).mappings().one()
    return MetricsResponse.model_validate(row)
