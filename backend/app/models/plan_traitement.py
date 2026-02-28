"""
Plan de traitement : séquences de séances et actes (M7).

Un plan est lié à un patient ; statut brouillon → proposé → accepté → en cours → terminé/abandonné.
Règle métier : une seule séance planifiée à la fois (pas de RDV d'avance).
"""

import enum
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampsMixin, repr_attrs

if TYPE_CHECKING:
    from app.models.patient import Patient


class StatutPlanEnum(str, enum.Enum):
    """Cycle de vie du plan de traitement (DOCUMENT-SYSTEME 8.1)."""
    brouillon = "brouillon"
    propose = "propose"
    accepte = "accepte"
    en_cours = "en_cours"
    termine = "termine"
    abandonne = "abandonne"


class PlanTraitement(Base, TimestampsMixin):
    """
    Plan de traitement : séquences de séances (contenu en JSON ou table dédiée).
    contenu_sequences : JSON décrivant les séances et actes (aligné avec spec).
    """

    __tablename__ = "plans_traitement"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id", ondelete="RESTRICT"), nullable=False)
    statut: Mapped[StatutPlanEnum] = mapped_column(
        default=StatutPlanEnum.brouillon,
        nullable=False,
    )
    contenu_sequences: Mapped[str | None] = mapped_column(Text, nullable=True)
    motif_abandon: Mapped[str | None] = mapped_column(String(255), nullable=True)

    patient: Mapped["Patient"] = relationship("Patient", back_populates="plans_traitement")

    def __repr__(self) -> str:
        return repr_attrs(self, "id", "patient_id", "statut")
