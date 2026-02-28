"""
Schémas RendezVous : création, mise à jour, annulation, réponse.

Règles métier (durée multiple de 10 min, pas de suppression) appliquées dans le service.
Annulation : statut + motif (pas de suppression physique).
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.rendez_vous import StatutRdvEnum, TypeCreneauEnum


def _duration_minutes_ok(date_debut: datetime, date_fin: datetime) -> bool:
    """True si la durée est strictement positive et multiple de 10 minutes (unité agenda)."""
    if date_fin <= date_debut:
        return False
    delta = date_fin - date_debut
    total_seconds = int(delta.total_seconds())
    return total_seconds % 600 == 0


class RendezVousBase(BaseModel):
    """Champs communs pour create et update."""
    patient_id: int
    praticien_id: int
    fauteuil_id: int | None = None
    date_debut: datetime
    date_fin: datetime
    type_creneau: TypeCreneauEnum = TypeCreneauEnum.hors_bloc
    actes_prevus: str | None = None
    dents_concernees: str | None = Field(None, max_length=100)
    presence_assistante: bool = False
    notes: str | None = None


class RendezVousCreate(RendezVousBase):
    """Création d'un RDV (statut initial = prevu). Durée doit être multiple de 10 min."""

    @model_validator(mode="after")
    def check_duration_10min(self):
        if not _duration_minutes_ok(self.date_debut, self.date_fin):
            raise ValueError("La durée du rendez-vous doit être un multiple de 10 minutes et date_fin > date_debut")
        return self


class RendezVousUpdate(BaseModel):
    """Mise à jour partielle (ex: confirmer, marquer honoré)."""
    date_debut: datetime | None = None
    date_fin: datetime | None = None
    type_creneau: TypeCreneauEnum | None = None
    actes_prevus: str | None = None
    dents_concernees: str | None = None
    presence_assistante: bool | None = None
    statut: StatutRdvEnum | None = None
    rappel_envoye: bool | None = None
    rappel_confirme: bool | None = None
    notes: str | None = None


class RendezVousAnnulation(BaseModel):
    """Corps pour annuler un RDV (règle : pas de suppression, uniquement statut + motif)."""
    motif_annulation: str = Field(..., min_length=1, max_length=255)


class RendezVousResponse(RendezVousBase):
    """RDV retourné par l'API (avec id, statut, rappels, traçabilité)."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    statut: StatutRdvEnum
    rappel_envoye: bool = False
    rappel_confirme: bool = False
    motif_annulation: str | None = None
    created_at: datetime
    updated_at: datetime
