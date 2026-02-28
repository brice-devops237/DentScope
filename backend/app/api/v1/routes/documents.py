"""Routes Documents (M6, M12)."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.dependencies import CurrentUser, SessionDep
from app.schemas.common import PaginationParams, paginated
from app.schemas.document import DocumentCreate, DocumentResponse, DocumentUpdate
from app.services.document_service import (
    create_document,
    delete_document,
    get_document,
    list_documents_by_patient,
    update_document,
)

router = APIRouter(prefix="/documents", tags=["documents"])


@router.get("", response_model=dict)
def list_documents(
    db: SessionDep,
    current_user: CurrentUser,
    patient_id: int,
    params: PaginationParams = Depends(),
):
    items, total = list_documents_by_patient(db, patient_id, skip=params.skip, limit=params.limit)
    return paginated(
        [DocumentResponse.model_validate(d) for d in items],
        total,
        params.skip,
        params.limit,
    )


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document_route(document_id: int, db: SessionDep, current_user: CurrentUser):
    doc = get_document(db, document_id)
    if doc is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document introuvable")
    return DocumentResponse.model_validate(doc)


@router.post("", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
def create_document_route(data: DocumentCreate, db: SessionDep, current_user: CurrentUser):
    return DocumentResponse.model_validate(
        create_document(db, data, auteur_id=current_user.id)
    )


@router.patch("/{document_id}", response_model=DocumentResponse)
def update_document_route(
    document_id: int,
    data: DocumentUpdate,
    db: SessionDep,
    current_user: CurrentUser,
):
    doc = get_document(db, document_id)
    if doc is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document introuvable")
    return DocumentResponse.model_validate(update_document(db, doc, data))


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document_route(document_id: int, db: SessionDep, current_user: CurrentUser):
    doc = get_document(db, document_id)
    if doc is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document introuvable")
    delete_document(db, doc)
