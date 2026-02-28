"""
Schémas communs : pagination, réponses génériques, énumérations réexportées.

Évite la duplication des paramètres de pagination et des formats de réponse dans toutes les routes.
"""

from pydantic import BaseModel, Field

from app.models.acte import CategorieActeEnum
from app.models.devis import StatutDevisEnum
from app.models.plan_traitement import StatutPlanEnum
from app.models.rendez_vous import StatutRdvEnum, TypeCreneauEnum
from app.models.utilisateur import RoleEnum


class PaginationParams(BaseModel):
    """Paramètres de pagination utilisés en query string (skip, limit)."""
    skip: int = Field(default=0, ge=0, le=10_000, description="Nombre d'éléments à sauter (max 10 000)")
    limit: int = Field(default=50, ge=1, le=200, description="Nombre max d'éléments à retourner")


class PaginatedResponse(BaseModel):
    """Enveloppe générique pour une liste paginée (items + total)."""
    items: list
    total: int
    skip: int
    limit: int


def paginated(items: list, total: int, skip: int, limit: int) -> dict:
    """Construit le dictionnaire pour PaginatedResponse (évite répétition dans les routes)."""
    return {"items": items, "total": total, "skip": skip, "limit": limit}


class MessageResponse(BaseModel):
    """Réponse simple pour les actions sans corps (ex: annulation RDV)."""
    message: str
