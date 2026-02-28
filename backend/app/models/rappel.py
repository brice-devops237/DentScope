"""
Rappel : rappels de contrôle et de RDV (M13).

Lié à un patient ; type (controle, rdv), date prévue, canal (sms, email), statut d'envoi.
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, Boolean, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import repr_attrs

if TYPE_CHECKING:
    from app.models.patient import Patient


class Rappel(Base):
    """
    Rappel programmé : contrôle périodique ou rappel de RDV ; envoi par SMS/email.
    """

    __tablename__ = "rappels"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    type_rappel: Mapped[str] = mapped_column(String(50), nullable=False)
    date_prevue: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    envoye: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    canal: Mapped[str | None] = mapped_column(String(20), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    patient: Mapped["Patient"] = relationship("Patient", back_populates="rappels")

    def __repr__(self) -> str:
        return repr_attrs(self, "id", "patient_id", "type_rappel", "envoye")
