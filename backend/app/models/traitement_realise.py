"""
Traitement réalisé : lien patient – acte – praticien (M10).

Enregistre les actes effectués à une séance (date, durée réelle, dents FDI, montants).
Alimente la facturation et les feuilles de soins. Traçabilité : seul le praticien
ou un admin peut modifier (règle métier appliquée dans le service).
"""

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Date, DateTime, ForeignKey, Integer, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampsMixin, repr_attrs

if TYPE_CHECKING:
    from app.models.acte import Acte
    from app.models.patient import Patient
    from app.models.utilisateur import Praticien


class TraitementRealise(Base, TimestampsMixin):
    """
    Un acte réalisé pour un patient à une date donnée, par un praticien.
    dents : notation FDI ou texte. Montants pour feuille de soins / attestation.
    """

    __tablename__ = "traitements_realises"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id", ondelete="RESTRICT"), nullable=False)
    acte_id: Mapped[int] = mapped_column(ForeignKey("actes.id", ondelete="RESTRICT"), nullable=False)
    praticien_id: Mapped[int] = mapped_column(ForeignKey("praticiens.id", ondelete="RESTRICT"), nullable=False)
    date_realisation: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    duree_reelle_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    dents: Mapped[str | None] = mapped_column(String(100), nullable=True)
    montant: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    rembourse_secu: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    rembourse_mutuelle: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    patient: Mapped["Patient"] = relationship("Patient", back_populates="traitements_realises")
    acte: Mapped["Acte"] = relationship("Acte", back_populates="traitements_realises")
    praticien: Mapped["Praticien"] = relationship(
        "Praticien",
        back_populates="traitements_realises",
        foreign_keys=[praticien_id],
    )

    def __repr__(self) -> str:
        return repr_attrs(self, "id", "patient_id", "acte_id", "date_realisation")
