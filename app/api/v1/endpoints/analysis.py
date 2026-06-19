import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.core.database import get_db
from app.models.analysis_job import AnalysisJob
from app.models.document import Document
from app.models.project import Project
from app.models.user import User
from app.schemas.analysis import AnalysisJobResponse
from app.services.ai.mock_text_analyzer import MockTextAnalyzer
from app.services.analysis_service import save_analysis_result

router = APIRouter()


@router.post(
    "/documents/{document_id}/analysis",
    response_model=AnalysisJobResponse,
    status_code=status.HTTP_201_CREATED,
)
def analyze_document(
    document_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> AnalysisJob:
    document = db.scalar(
        select(Document)
        .join(Project, Project.id == Document.project_id)
        .where(
            Document.id == document_id,
            Project.user_id == current_user.id,
        )
    )
    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found.",
    )

    analyzer = MockTextAnalyzer()
    started_at = datetime.now(timezone.utc)
    analysis_output = analyzer.analyze(document.content)
    finished_at = datetime.now(timezone.utc)

    return save_analysis_result(
        db,
        document_id=document.id,
        requested_by=current_user.id,
        analysis_output=analysis_output,
        started_at=started_at,
        finished_at=finished_at,
    )
