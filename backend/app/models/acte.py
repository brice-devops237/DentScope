"""
Acte (nomenclature) : référentiel des actes (M4).

Code, libellé, durée type, taux horaire cible, catégorie. Utilisé pour les RDV (durée),
les traitements réalisés, les devis. Un acte ne peut pas être supprimé s'il est utilisé,
seulement désactivé (champ actif).
"""

import enum
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampsMixin, repr_attrs

if TYPE_CHECKING:
    from app.models.devis import LigneDevis
    from app.models.traitement_realise import TraitementRealise


class CategorieActeEnum(str, enum.Enum):
    """Catégories d'actes alignées sur MODELES-DONNEES.md."""
    prevention = "prevention"
    conservateur = "conservateur"
    endo = "endo"
    prothese = "prothese"
    chirurgie = "chirurgie"
    paro = "paro"
    ortho = "ortho"
    urgence = "urgence"
    autre = "autre"


class Acte(Base, TimestampsMixin):
    """
    Nomenclature des actes : code (NGAP/interne), libellé, durée en minutes, taux horaire cible, catégorie.
    duree_minutes sert au chronométrage et au calcul de la durée des RDV.
    """

    __tablename__ = "actes"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    libelle: Mapped[str] = mapped_column(String(255), nullable=False)
    duree_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=30)
    taux_horaire_cible: Mapped[float | None] = mapped_column(Float, nullable=True)
    categorie: Mapped[CategorieActeEnum] = mapped_column(
        default=CategorieActeEnum.autre,
        nullable=False,
    )
    actif: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    traitements_realises: Mapped[list["TraitementRealise"]] = relationship(
        "TraitementRealise",
        back_populates="acte",
        lazy="select",
    )
    lignes_devis: Mapped[list["LigneDevis"]] = relationship(
        "LigneDevis",
        back_populates="acte",
        lazy="select",
    )

    def __repr__(self) -> str:
        return repr_attrs(self, "id", "code", "libelle")
