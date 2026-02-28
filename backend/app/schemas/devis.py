"""
Schémas Devis et LigneDevis : création, réponse.

Tarifs figés à l'édition ; les lignes contiennent acte_id (optionnel) + libellé, quantité, prix_unitaire.
"""

from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models.devis import StatutDevisEnum


class LigneDevisCreate(BaseModel):
    """Une ligne de devis (acte optionnel si acte hors nomenclature)."""
    acte_id: int | None = None
    libelle: str = Field(..., max_length=255)
    quantite: int = Field(1, ge=1)
    prix_unitaire: Decimal = Field(..., ge=0)
    dents: str | None = Field(None, max_length=100)


class LigneDevisResponse(LigneDevisCreate):
    """Ligne avec id."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    devis_id: int


class DevisBase(BaseModel):
    """Champs communs."""
    patient_id: int
    praticien_id: int
    date_creation: date
    date_validite: date | None = None
    statut: StatutDevisEnum = StatutDevisEnum.brouillon


class DevisCreate(DevisBase):
    """Création d'un devis avec ses lignes."""
    lignes: list[LigneDevisCreate] = Field(default_factory=list)
    total_ttc: Decimal | None = None
    reste_a_charge_estime: Decimal | None = None


class DevisUpdate(BaseModel):
    """Mise à jour partielle (statut, dates, totaux)."""
    date_validite: date | None = None
    statut: StatutDevisEnum | None = None
    total_ttc: Decimal | None = None
    reste_a_charge_estime: Decimal | None = None


class DevisResponse(DevisBase):
    """Devis retourné avec lignes et totaux."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    total_ttc: Decimal | None = None
    reste_a_charge_estime: Decimal | None = None
    lignes: list[LigneDevisResponse] = []
    created_at: datetime
    updated_at: datetime
