"""
Audit log : traçabilité des actions sensibles (M20).

Enregistre qui a fait quoi, quand, sur quelle table/enregistrement. Ancienne et nouvelle valeur
optionnelles. Non modifiable par les utilisateurs. Conservation selon durée légale.
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import repr_attrs

if TYPE_CHECKING:
    from app.models.utilisateur import Utilisateur


class AuditLog(Base):
    """
    Une entrée d'audit : utilisateur, action, table et enregistrement concernés, ancienne/nouvelle valeur.
    """

    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    utilisateur_id: Mapped[int | None] = mapped_column(
        ForeignKey("utilisateurs.id", ondelete="SET NULL"),
        nullable=True,
    )
    action: Mapped[str] = mapped_column(String(50), nullable=False)
    table_concernée: Mapped[str] = mapped_column(String(100), nullable=False)
    enregistrement_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    ancienne_valeur: Mapped[str | None] = mapped_column(Text, nullable=True)
    nouvelle_valeur: Mapped[str | None] = mapped_column(Text, nullable=True)
    date_action: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    utilisateur: Mapped["Utilisateur | None"] = relationship(
        "Utilisateur",
        back_populates="audit_logs",
        foreign_keys=[utilisateur_id],
    )

    def __repr__(self) -> str:
        return repr_attrs(self, "id", "utilisateur_id", "action", "table_concernée")
