"""
Utilisateur (équipe du cabinet) et Praticien.

Utilisateur : compte de connexion (email, mot de passe haché, rôle).
Praticien : extension métier (RPPS, spécialités, plages urgences, taux horaire).
Relation 1-1 : un Utilisateur peut être lié à un Praticien (rôle praticien).
Les rôles possibles sont définis dans le type RoleEnum (cohérent avec SPECIFICATIONS).
"""

import enum
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampsMixin, repr_attrs

if TYPE_CHECKING:
    from app.models.audit_log import AuditLog
    from app.models.devis import Devis
    from app.models.rendez_vous import RendezVous
    from app.models.traitement_realise import TraitementRealise


class RoleEnum(str, enum.Enum):
    """Rôles utilisateur alignés sur le document système (M1 – Identité et accès)."""
    admin = "admin"
    praticien = "praticien"
    assistante = "assistante"
    secretaire = "secretaire"
    coordinateur = "coordinateur"


class Utilisateur(Base, TimestampsMixin):
    """
    Compte de connexion d'un membre de l'équipe du cabinet.
    Un utilisateur a un seul rôle ; si rôle praticien, un enregistrement Praticien peut y être lié.
    """

    __tablename__ = "utilisateurs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    nom: Mapped[str] = mapped_column(String(100), nullable=False)
    prenom: Mapped[str] = mapped_column(String(100), nullable=False)
    mot_de_passe_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[RoleEnum] = mapped_column(Enum(RoleEnum), nullable=False, default=RoleEnum.secretaire)
    actif: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    derniere_connexion: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    failed_login_attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    locked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relation 1-1 inverse : un utilisateur peut être un praticien (Praticien.utilisateur_id → utilisateurs.id).
    praticien: Mapped["Praticien | None"] = relationship(
        "Praticien",
        back_populates="utilisateur",
        uselist=False,
        lazy="select",
    )
    # Lazy "select" : les audit logs ne sont chargés que si accédés (évite N+1 si pas besoin).
    audit_logs: Mapped[list["AuditLog"]] = relationship(
        "AuditLog",
        back_populates="utilisateur",
        lazy="select",
        foreign_keys="AuditLog.utilisateur_id",
    )

    def __repr__(self) -> str:
        return repr_attrs(self, "id", "email", "role")


class Praticien(Base):
    """
    Extension métier pour un utilisateur de rôle praticien.
    Contient RPPS, spécialités, plages d'urgences par jour (JSON), taux horaire cible.
    """

    __tablename__ = "praticiens"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    utilisateur_id: Mapped[int] = mapped_column(
        ForeignKey("utilisateurs.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    rpps: Mapped[str | None] = mapped_column(String(20), nullable=True, index=True)
    specialites: Mapped[list[str] | None] = mapped_column(Text, nullable=True)  # JSON array en texte ou JSONB selon SGBD
    plages_urgences_par_jour: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON
    taux_horaire_cible: Mapped[float | None] = mapped_column(nullable=True)

    utilisateur: Mapped["Utilisateur"] = relationship("Utilisateur", back_populates="praticien")
    rendez_vous: Mapped[list["RendezVous"]] = relationship(
        "RendezVous",
        back_populates="praticien",
        lazy="select",
        foreign_keys="RendezVous.praticien_id",
    )
    traitements_realises: Mapped[list["TraitementRealise"]] = relationship(
        "TraitementRealise",
        back_populates="praticien",
        lazy="select",
    )
    devis: Mapped[list["Devis"]] = relationship(
        "Devis",
        back_populates="praticien",
        lazy="select",
        foreign_keys="Devis.praticien_id",
    )

    def __repr__(self) -> str:
        return repr_attrs(self, "id", "utilisateur_id", "rpps")
