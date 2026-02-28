"""Schémas Cabinet et Fauteuil (M2)."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CabinetBase(BaseModel):
    raison_sociale: str = Field(..., max_length=255)
    adresse: str | None = None
    code_postal: str | None = Field(None, max_length=10)
    ville: str | None = Field(None, max_length=100)
    telephone: str | None = Field(None, max_length=20)
    email: str | None = Field(None, max_length=255)
    siret: str | None = Field(None, max_length=14)
    horaires_ouverture: str | None = None
    jours_feries: str | None = None


class CabinetCreate(CabinetBase):
    pass


class CabinetUpdate(BaseModel):
    raison_sociale: str | None = None
    adresse: str | None = None
    code_postal: str | None = None
    ville: str | None = None
    telephone: str | None = None
    email: str | None = None
    siret: str | None = None
    horaires_ouverture: str | None = None
    jours_feries: str | None = None


class CabinetResponse(CabinetBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
    updated_at: datetime


class FauteuilBase(BaseModel):
    cabinet_id: int
    libelle: str = Field(..., max_length=50)
    localisation: str | None = Field(None, max_length=100)


class FauteuilCreate(FauteuilBase):
    pass


class FauteuilUpdate(BaseModel):
    libelle: str | None = None
    localisation: str | None = None


class FauteuilResponse(FauteuilBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
