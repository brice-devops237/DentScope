"""Schémas Document (M6, M12)."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DocumentBase(BaseModel):
    patient_id: int
    type_document: str = Field(..., max_length=50)
    chemin_fichier: str = Field(..., max_length=500)
    date_document: datetime | None = None
    auteur_id: int | None = None


class DocumentCreate(DocumentBase):
    pass


class DocumentUpdate(BaseModel):
    type_document: str | None = None
    chemin_fichier: str | None = None
    date_document: datetime | None = None


class DocumentResponse(DocumentBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
