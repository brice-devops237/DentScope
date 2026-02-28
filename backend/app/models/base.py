"""
Mixins réutilisables pour les modèles SQLAlchemy.

Évite la duplication des colonnes created_at/updated_at et des méthodes communes.
Tous les modèles qui en ont besoin héritent de TimestampsMixin.
"""

from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class TimestampsMixin:
    """
    Ajoute created_at et updated_at à un modèle.
    updated_at est rafraîchi par un trigger ou par le code métier (services).
    """

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


def repr_attrs(obj: Any, *attrs: str) -> str:
    """
    Génère une représentation string d'un modèle pour debug (ex: Patient(id=1, nom='Dupont')).
    Chaque attribut est lu depuis l'instance ; utilisé dans __repr__ des modèles.
    """
    parts = [f"{a}={getattr(obj, a, '?')!r}" for a in attrs]
    return f"{obj.__class__.__name__}({', '.join(parts)})"
