"""Schémas Plan de traitement (M7)."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.plan_traitement import StatutPlanEnum


class PlanTraitementBase(BaseModel):
    patient_id: int
    statut: StatutPlanEnum = StatutPlanEnum.brouillon
    contenu_sequences: str | None = None
    motif_abandon: str | None = Field(None, max_length=255)


class PlanTraitementCreate(PlanTraitementBase):
    pass


class PlanTraitementUpdate(BaseModel):
    statut: StatutPlanEnum | None = None
    contenu_sequences: str | None = None
    motif_abandon: str | None = None


class PlanTraitementResponse(PlanTraitementBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
    updated_at: datetime
