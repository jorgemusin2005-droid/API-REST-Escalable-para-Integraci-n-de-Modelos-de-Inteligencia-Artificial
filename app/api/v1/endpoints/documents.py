import uuid

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.core.database import get_db
from app.models.document import Document
from app.models.project import Project
from app.models.user import User
from app.schemas.document import DocumentCreate, DocumentResponse

router = APIRouter()


def get_owned_project(
    project_id: uuid.UUID,
    db: Session,
    current_user: User,
) -> Project:
    project = db.scalar(
        select(Project).where(
            Project.id == project_id,
            Project.user_id == current_user.id,
        )
    )
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found.",
        )
    return project


@router.post(
    "/projects/{project_id}/documents",
    response_model=DocumentResponse,
    response_model_by_alias=False,
    status_code=status.HTTP_201_CREATED,
)
def create_document(
    project_id: uuid.UUID,
    document_in: DocumentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Document:
    get_owned_project(project_id, db, current_user)

    document = Document(
        project_id=project_id,
        title=document_in.title,
        content=document_in.content,
        language=document_in.language,
        source=document_in.source,
        metadata_=document_in.metadata,
    )
    db.add(document)
    db.commit()
    db.refresh(document)

    return document


@router.get(
    "/projects/{project_id}/documents",
    response_model=list[DocumentResponse],
    response_model_by_alias=False,
)
def list_documents(
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> list[Document]:
    get_owned_project(project_id, db, current_user)

    return list(
        db.scalars(
            select(Document)
            .where(Document.project_id == project_id)
            .order_by(Document.created_at.desc())
        )
    )


@router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Response:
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

    db.delete(document)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
