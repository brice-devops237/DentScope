"""
Document : pièces jointes au dossier patient (M6, M12).

Types : radio, photo, courrier, ordonnance, certificat, etc. Fichier stocké (chemin ou blob selon besoin).
Traçabilité : auteur et date. Suppression réservée au praticien ou admin (règle métier en service).
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import repr_attrs

if TYPE_CHECKING:
    from app.models.patient import Patient


class Document(Base):
    """
    Document rattaché à un patient : type, chemin fichier ou référence stockage, date, auteur.
    """

    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    type_document: Mapped[str] = mapped_column(String(50), nullable=False)
    chemin_fichier: Mapped[str] = mapped_column(String(500), nullable=False)
    date_document: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    auteur_id: Mapped[int | None] = mapped_column(ForeignKey("utilisateurs.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    patient: Mapped["Patient"] = relationship("Patient", back_populates="documents")

    def __repr__(self) -> str:
        return repr_attrs(self, "id", "patient_id", "type_document")
