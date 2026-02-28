"""Schémas Praticien (extension Utilisateur)."""

from pydantic import BaseModel, ConfigDict, Field


class PraticienBase(BaseModel):
    utilisateur_id: int
    rpps: str | None = Field(None, max_length=20)
    specialites: str | None = None
    plages_urgences_par_jour: str | None = None
    taux_horaire_cible: float | None = None


class PraticienCreate(PraticienBase):
    pass


class PraticienUpdate(BaseModel):
    rpps: str | None = None
    specialites: str | None = None
    plages_urgences_par_jour: str | None = None
    taux_horaire_cible: float | None = None


class PraticienResponse(PraticienBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
