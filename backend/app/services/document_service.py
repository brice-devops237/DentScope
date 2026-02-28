"""Service Document (M6, M12)."""

from typing import Sequence

from sqlalchemy.orm import Session

from app.models.document import Document
from app.schemas.document import DocumentCreate, DocumentUpdate


def create_document(db: Session, data: DocumentCreate, auteur_id: int | None = None) -> Document:
    doc = Document(
        patient_id=data.patient_id,
        type_document=data.type_document,
        chemin_fichier=data.chemin_fichier,
        date_document=data.date_document,
        auteur_id=auteur_id or data.auteur_id,
    )
    db.add(doc)
    db.flush()
    return doc


def get_document(db: Session, document_id: int) -> Document | None:
    return db.get(Document, document_id)


def list_documents_by_patient(
    db: Session,
    patient_id: int,
    skip: int = 0,
    limit: int = 50,
) -> tuple[Sequence[Document], int]:
    q = db.query(Document).filter(Document.patient_id == patient_id)
    total = q.count()
    items = q.order_by(Document.created_at.desc()).offset(skip).limit(limit).all()
    return items, total


def update_document(db: Session, doc: Document, data: DocumentUpdate) -> Document:
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if hasattr(doc, key):
            setattr(doc, key, value)
    db.add(doc)
    db.flush()
    return doc


def delete_document(db: Session, doc: Document) -> None:
    db.delete(doc)
    db.flush()
