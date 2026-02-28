"""
Protocole : protocoles cliniques, administratifs, logistiques (M16).

Versionning et catégorie. Contenu en texte ou JSON. Diffusion à l'équipe (lecture seule sauf admin/praticien).
"""

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampsMixin, repr_attrs


class Protocole(Base, TimestampsMixin):
    """
    Protocole : nom, catégorie (clinique, admin, logistique), contenu, version.
    """

    __tablename__ = "protocoles"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nom: Mapped[str] = mapped_column(String(255), nullable=False)
    categorie: Mapped[str] = mapped_column(String(50), nullable=False)
    contenu: Mapped[str | None] = mapped_column(Text, nullable=True)
    version: Mapped[str | None] = mapped_column(String(20), nullable=True)

    def __repr__(self) -> str:
        return repr_attrs(self, "id", "nom", "categorie")
