"""
Cabinet et fauteuils (paramétrage M2).

Un cabinet représente un lieu d'exercice (raison sociale, adresse, horaires).
Un fauteuil est un poste de travail dans un cabinet (optionnel pour les RDV).
Relation 1-N : un cabinet a plusieurs fauteuils.
"""

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampsMixin, repr_attrs

if TYPE_CHECKING:
    from app.models.rendez_vous import RendezVous


class Cabinet(Base, TimestampsMixin):
    """
    Fiche cabinet : raison sociale, coordonnées, horaires (JSON ou table dédiée selon besoin).
    Pour un MVP, horaires_ouverture et jours_feries peuvent être du JSON en Text.
    """

    __tablename__ = "cabinets"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    raison_sociale: Mapped[str] = mapped_column(String(255), nullable=False)
    adresse: Mapped[str | None] = mapped_column(Text, nullable=True)
    code_postal: Mapped[str | None] = mapped_column(String(10), nullable=True)
    ville: Mapped[str | None] = mapped_column(String(100), nullable=True)
    telephone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    siret: Mapped[str | None] = mapped_column(String(14), nullable=True)
    horaires_ouverture: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON par jour
    jours_feries: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON ou liste de dates

    fauteuils: Mapped[list["Fauteuil"]] = relationship(
        "Fauteuil",
        back_populates="cabinet",
        lazy="select",
    )

    def __repr__(self) -> str:
        return repr_attrs(self, "id", "raison_sociale")


class Fauteuil(Base):
    """
    Poste de travail (fauteuil) dans un cabinet. Optionnel pour un RDV (fauteuil_id nullable).
    """

    __tablename__ = "fauteuils"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    cabinet_id: Mapped[int] = mapped_column(ForeignKey("cabinets.id", ondelete="CASCADE"), nullable=False)
    libelle: Mapped[str] = mapped_column(String(50), nullable=False)
    localisation: Mapped[str | None] = mapped_column(String(100), nullable=True)

    cabinet: Mapped["Cabinet"] = relationship("Cabinet", back_populates="fauteuils")
    rendez_vous: Mapped[list["RendezVous"]] = relationship(
        "RendezVous",
        back_populates="fauteuil",
        lazy="select",
        foreign_keys="RendezVous.fauteuil_id",
    )

    def __repr__(self) -> str:
        return repr_attrs(self, "id", "cabinet_id", "libelle")
