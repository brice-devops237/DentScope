"""
Paiement : encaissements et suivi des recettes (M11).

Un paiement est lié à un patient ; optionnellement à une facture ou attestation.
Pas de suppression physique : contre-passation (mouvement inverse) avec traçabilité.
"""

import enum
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampsMixin, repr_attrs

if TYPE_CHECKING:
    from app.models.patient import Patient


class ModePaiementEnum(str, enum.Enum):
    """Modes de paiement (MODELES-DONNEES)."""
    especes = "especes"
    cb = "cb"
    virement = "virement"
    tiers_payant = "tiers_payant"
    cheque = "cheque"


class Paiement(Base, TimestampsMixin):
    """
    Encaissement : date, montant, mode (espèces, CB, virement, tiers_payant).
    facture_id / attestation_id optionnels pour lien avec documents (à implémenter si besoin).
    """

    __tablename__ = "paiements"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id", ondelete="RESTRICT"), nullable=False)
    date_paiement: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    montant: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    mode: Mapped[str] = mapped_column(String(50), nullable=False)
    reference: Mapped[str | None] = mapped_column(String(100), nullable=True)
    paiement_contrepassant_id: Mapped[int | None] = mapped_column(ForeignKey("paiements.id", ondelete="SET NULL"), nullable=True)
    facture_id: Mapped[int | None] = mapped_column(nullable=True)
    attestation_id: Mapped[int | None] = mapped_column(nullable=True)

    patient: Mapped["Patient"] = relationship("Patient", back_populates="paiements")

    def __repr__(self) -> str:
        return repr_attrs(self, "id", "patient_id", "montant", "date_paiement")
