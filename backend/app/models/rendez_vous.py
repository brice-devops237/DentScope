"""
Rendez-vous : créneaux agenda en unité 10 min (M8).

Règles métier : pas de suppression physique (annulation avec statut), type bloc/hors_bloc/urgence,
plages urgences réservées, rappel et confirmation. Conforme DOCUMENT-SYSTEME (agenda, pas de RDV d'avance).
"""

import enum
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampsMixin, repr_attrs

if TYPE_CHECKING:
    from app.models.fauteuil import Fauteuil
    from app.models.patient import Patient
    from app.models.praticien import Praticien


class TypeCreneauEnum(str, enum.Enum):
    """Type de créneau selon la gestion blocs / hors blocs / urgences."""
    bloc = "bloc"
    hors_bloc = "hors_bloc"
    urgence = "urgence"


class StatutRdvEnum(str, enum.Enum):
    """Statuts du cycle de vie d'un RDV. Aucune suppression : uniquement annulé."""
    prevu = "prevu"
    confirme = "confirme"
    honore = "honore"
    non_honore = "non_honore"
    annule = "annule"


class RendezVous(Base, TimestampsMixin):
    """
    Un rendez-vous : patient, praticien, fauteuil (optionnel), date/heure, type créneau, statut.
    actes_prevus et dents_concernees : texte ou JSON. Rappel et confirmation suivis par des booléens.
    """

    __tablename__ = "rendez_vous"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id", ondelete="RESTRICT"), nullable=False)
    praticien_id: Mapped[int] = mapped_column(ForeignKey("praticiens.id", ondelete="RESTRICT"), nullable=False)
    fauteuil_id: Mapped[int | None] = mapped_column(ForeignKey("fauteuils.id", ondelete="SET NULL"), nullable=True)
    date_debut: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    date_fin: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    type_creneau: Mapped[TypeCreneauEnum] = mapped_column(
        default=TypeCreneauEnum.hors_bloc,
        nullable=False,
    )
    actes_prevus: Mapped[str | None] = mapped_column(Text, nullable=True)
    dents_concernees: Mapped[str | None] = mapped_column(String(100), nullable=True)
    presence_assistante: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    statut: Mapped[StatutRdvEnum] = mapped_column(
        default=StatutRdvEnum.prevu,
        nullable=False,
    )
    rappel_envoye: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    rappel_confirme: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    motif_annulation: Mapped[str | None] = mapped_column(String(255), nullable=True)

    patient: Mapped["Patient"] = relationship("Patient", back_populates="rendez_vous")
    praticien: Mapped["Praticien"] = relationship(
        "Praticien",
        back_populates="rendez_vous",
        foreign_keys=[praticien_id],
    )
    fauteuil: Mapped["Fauteuil | None"] = relationship(
        "Fauteuil",
        back_populates="rendez_vous",
        foreign_keys=[fauteuil_id],
    )

    def __repr__(self) -> str:
        return repr_attrs(self, "id", "patient_id", "date_debut", "statut")
