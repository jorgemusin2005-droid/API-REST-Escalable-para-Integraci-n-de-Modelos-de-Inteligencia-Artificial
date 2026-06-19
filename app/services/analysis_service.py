from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy.orm import Session

from app.models.analysis_category import AnalysisCategory
from app.models.analysis_job import AnalysisJob
from app.models.analysis_result import AnalysisResult


def save_analysis_result(
    db: Session,
    *,
    document_id,
    requested_by,
    analysis_output: dict[str, Any],
    started_at: datetime,
    finished_at: datetime,
) -> AnalysisJob:
    confidence = Decimal(str(analysis_output["confidence"]))

    job = AnalysisJob(
        document_id=document_id,
        requested_by=requested_by,
        status="completed",
        started_at=started_at,
        finished_at=finished_at,
    )
    result = AnalysisResult(
        job=job,
        sentiment=str(analysis_output["sentiment"]),
        confidence=confidence,
        summary=str(analysis_output["summary"]),
        raw_output=analysis_output,
    )
    result.categories = [
        AnalysisCategory(
            category=str(category),
            score=confidence,
        )
        for category in analysis_output.get("categories", [])
    ]

    try:
        db.add(job)
        db.add(result)
        db.commit()
    except Exception:
        db.rollback()
        raise

    db.refresh(job)
    return job
