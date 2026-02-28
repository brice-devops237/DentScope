"""
Devis et lignes de devis (M7).

Un devis est lié à un patient et un praticien ; il contient des lignes (acte, quantité, prix, dents).
Tarifs figés à l'édition. Statut : brouillon, envoyé, accepté, refusé.
"""

import enum
from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Date, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampsMixin, repr_attrs

if TYPE_CHECKING:
    from app.models.acte import Acte
    from app.models.patient import Patient


class StatutDevisEnum(str, enum.Enum):
    """Cycle de vie du devis (DOCUMENT-SYSTEME 8.1)."""
    brouillon = "brouillon"
    envoye = "envoye"
    accepte = "accepte"
    refuse = "refuse"


class Devis(Base, TimestampsMixin):
    """
    Devis : en-tête (patient, praticien, dates, total, reste à charge, statut).
    Les lignes sont dans LigneDevis. total_ttc et reste_a_charge_estime peuvent être
    calculés à la volée ou stockés pour historique.
    """

    __tablename__ = "devis"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id", ondelete="RESTRICT"), nullable=False)
    praticien_id: Mapped[int] = mapped_column(ForeignKey("praticiens.id", ondelete="RESTRICT"), nullable=False)
    date_creation: Mapped[date] = mapped_column(Date, nullable=False)
    date_validite: Mapped[date | None] = mapped_column(Date, nullable=True)
    total_ttc: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    reste_a_charge_estime: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    statut: Mapped[StatutDevisEnum] = mapped_column(
        default=StatutDevisEnum.brouillon,
        nullable=False,
    )

    patient: Mapped["Patient"] = relationship("Patient", back_populates="devis")
    praticien: Mapped["Praticien"] = relationship(
        "Praticien",
        back_populates="devis",
        foreign_keys=[praticien_id],
    )
    lignes: Mapped[list["LigneDevis"]] = relationship(
        "LigneDevis",
        back_populates="devis",
        lazy="select",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return repr_attrs(self, "id", "patient_id", "statut")


class LigneDevis(Base):
    """
    Une ligne de devis : acte, libellé (copie ou personnalisé), quantité, prix unitaire, dents.
    """

    __tablename__ = "lignes_devis"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    devis_id: Mapped[int] = mapped_column(ForeignKey("devis.id", ondelete="CASCADE"), nullable=False)
    acte_id: Mapped[int | None] = mapped_column(ForeignKey("actes.id", ondelete="SET NULL"), nullable=True)
    libelle: Mapped[str] = mapped_column(String(255), nullable=False)
    quantite: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    prix_unitaire: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    dents: Mapped[str | None] = mapped_column(String(100), nullable=True)

    devis: Mapped["Devis"] = relationship("Devis", back_populates="lignes")
    acte: Mapped["Acte | None"] = relationship(
        "Acte",
        back_populates="lignes_devis",
        foreign_keys=[acte_id],
    )

    def __repr__(self) -> str:
        return repr_attrs(self, "id", "devis_id", "libelle")
