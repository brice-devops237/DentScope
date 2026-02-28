"""
Patient : dossier identité, médical et administratif (M3).

Conforme MODELES-DONNEES.md et DOCUMENT-SYSTEME (dossier patient, traçabilité, RGPD).
Toute modification sensible doit être tracée (audit log côté service).
"""

from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import Date, ForeignKey, String, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampsMixin, repr_attrs

if TYPE_CHECKING:
    from app.models.devis import Devis
    from app.models.document import Document
    from app.models.paiement import Paiement
    from app.models.plan_traitement import PlanTraitement
    from app.models.rappel import Rappel
    from app.models.rendez_vous import RendezVous
    from app.models.traitement_realise import TraitementRealise


class Patient(Base, TimestampsMixin):
    """
    Dossier patient : identité, sécurité sociale, mutuelle, médical, consentements.
    created_by stocke l'id utilisateur ayant créé le dossier (traçabilité).
    """

    __tablename__ = "patients"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nom: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    prenom: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    civilite: Mapped[str | None] = mapped_column(String(10), nullable=True)
    date_naissance: Mapped[date | None] = mapped_column(Date, nullable=True)
    sexe: Mapped[str | None] = mapped_column(String(1), nullable=True)
    lieu_naissance: Mapped[str | None] = mapped_column(String(100), nullable=True)
    nationalite: Mapped[str | None] = mapped_column(String(50), nullable=True)
    adresse: Mapped[str | None] = mapped_column(Text, nullable=True)
    code_postal: Mapped[str | None] = mapped_column(String(10), nullable=True)
    ville: Mapped[str | None] = mapped_column(String(100), nullable=True)
    telephone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    nss: Mapped[str | None] = mapped_column(String(15), nullable=True, index=True)
    mutuelle: Mapped[str | None] = mapped_column(String(100), nullable=True)
    numero_adherent: Mapped[str | None] = mapped_column(String(50), nullable=True)
    date_creation: Mapped[date | None] = mapped_column(Date, nullable=True)
    date_derniere_visite: Mapped[date | None] = mapped_column(Date, nullable=True)
    medecin_traitant: Mapped[str | None] = mapped_column(String(200), nullable=True)
    allergies: Mapped[str | None] = mapped_column(Text, nullable=True)
    antecedents: Mapped[str | None] = mapped_column(Text, nullable=True)
    consentements: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON : RGPD, soins
    created_by: Mapped[int | None] = mapped_column(ForeignKey("utilisateurs.id", ondelete="SET NULL"), nullable=True)
    actif: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    titulaire_id: Mapped[int | None] = mapped_column(ForeignKey("patients.id", ondelete="SET NULL"), nullable=True)
    memo: Mapped[str | None] = mapped_column(Text, nullable=True)

    rendez_vous: Mapped[list["RendezVous"]] = relationship(
        "RendezVous",
        back_populates="patient",
        lazy="select",
    )
    traitements_realises: Mapped[list["TraitementRealise"]] = relationship(
        "TraitementRealise",
        back_populates="patient",
        lazy="select",
    )
    devis: Mapped[list["Devis"]] = relationship(
        "Devis",
        back_populates="patient",
        lazy="select",
    )
    paiements: Mapped[list["Paiement"]] = relationship(
        "Paiement",
        back_populates="patient",
        lazy="select",
    )
    plans_traitement: Mapped[list["PlanTraitement"]] = relationship(
        "PlanTraitement",
        back_populates="patient",
        lazy="select",
    )
    documents: Mapped[list["Document"]] = relationship(
        "Document",
        back_populates="patient",
        lazy="select",
    )
    rappels: Mapped[list["Rappel"]] = relationship(
        "Rappel",
        back_populates="patient",
        lazy="select",
    )

    def __repr__(self) -> str:
        return repr_attrs(self, "id", "nom", "prenom")
