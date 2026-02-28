"""
Schémas Paiement et TraitementRealise.

Paiement : encaissement (pas de suppression ; contre-passation en service).
Mode validé contre ModePaiementEnum pour cohérence des données.
TraitementRealise : acte réalisé (lien patient, acte, praticien, montants).
"""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models.paiement import ModePaiementEnum


class PaiementCreate(BaseModel):
    """Création d'un encaissement. mode doit être une valeur du référentiel."""
    patient_id: int
    date_paiement: datetime
    montant: Decimal = Field(..., ge=0)
    mode: ModePaiementEnum = Field(..., description="Mode de paiement (especes, cb, virement, tiers_payant, cheque)")
    reference: str | None = Field(None, max_length=100)


class PaiementResponse(PaiementCreate):
    """Paiement retourné par l'API."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class ContrePassationRequest(BaseModel):
    """Corps pour contre-passation d'un paiement."""
    motif: str = Field(..., min_length=1, max_length=255)


class TraitementRealiseCreate(BaseModel):
    """Saisie d'un acte réalisé (M10)."""
    patient_id: int
    acte_id: int
    praticien_id: int
    date_realisation: datetime
    duree_reelle_minutes: int | None = None
    dents: str | None = Field(None, max_length=100)
    montant: Decimal | None = None
    rembourse_secu: Decimal | None = None
    rembourse_mutuelle: Decimal | None = None
    notes: str | None = None


class TraitementRealiseResponse(TraitementRealiseCreate):
    """Traitement réalisé retourné par l'API."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
