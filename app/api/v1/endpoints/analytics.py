import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.analytics import CategoryAnalyticsItem, SentimentDistributionItem
from app.services.analytics_service import (
    get_category_analytics,
    get_sentiment_distribution,
)

router = APIRouter()


@router.get(
    "/projects/{project_id}/analytics/sentiment-distribution",
    response_model=list[SentimentDistributionItem],
)
def read_sentiment_distribution(
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> list[SentimentDistributionItem]:
    return get_sentiment_distribution(
        db,
        project_id=project_id,
        user_id=current_user.id,
    )


@router.get(
    "/projects/{project_id}/analytics/categories",
    response_model=list[CategoryAnalyticsItem],
)
def read_category_analytics(
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> list[CategoryAnalyticsItem]:
    return get_category_analytics(
        db,
        project_id=project_id,
        user_id=current_user.id,
    )
