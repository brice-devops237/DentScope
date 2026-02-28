"""
Schémas Acte : nomenclature (création, mise à jour, réponse).

Un acte ne peut pas être supprimé s'il est utilisé ; désactivation via actif=False (service).
"""

from pydantic import BaseModel, ConfigDict, Field

from app.models.acte import CategorieActeEnum


class ActeBase(BaseModel):
    """Champs communs."""
    code: str = Field(..., max_length=20)
    libelle: str = Field(..., max_length=255)
    duree_minutes: int = Field(30, ge=1, le=480)
    taux_horaire_cible: float | None = None
    categorie: CategorieActeEnum = CategorieActeEnum.autre


class ActeCreate(ActeBase):
    """Création d'un acte dans la nomenclature."""
    pass


class ActeUpdate(BaseModel):
    """Mise à jour partielle (désactivation = actif False)."""
    code: str | None = Field(None, max_length=20)
    libelle: str | None = Field(None, max_length=255)
    duree_minutes: int | None = Field(None, ge=1, le=480)
    taux_horaire_cible: float | None = None
    categorie: CategorieActeEnum | None = None
    actif: bool | None = None


class ActeResponse(ActeBase):
    """Acte retourné par l'API."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    actif: bool = True
