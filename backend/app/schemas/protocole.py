"""Schémas Protocole (M16)."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProtocoleBase(BaseModel):
    nom: str = Field(..., max_length=255)
    categorie: str = Field(..., max_length=50)
    contenu: str | None = None
    version: str | None = Field(None, max_length=20)


class ProtocoleCreate(ProtocoleBase):
    pass


class ProtocoleUpdate(BaseModel):
    nom: str | None = None
    categorie: str | None = None
    contenu: str | None = None
    version: str | None = None


class ProtocoleResponse(ProtocoleBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
    updated_at: datetime
