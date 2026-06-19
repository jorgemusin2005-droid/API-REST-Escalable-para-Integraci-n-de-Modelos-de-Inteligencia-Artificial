from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.analytics import MetricsResponse
from app.services.analytics_service import get_analysis_metrics

router = APIRouter()


@router.get("/metrics", response_model=MetricsResponse)
def read_metrics(db: Session = Depends(get_db)) -> MetricsResponse:
    return get_analysis_metrics(db)
