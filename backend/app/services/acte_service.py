"""
Service Acte : CRUD nomenclature.

Règle métier : un acte utilisé (traitement réalisé, ligne de devis) ne peut pas être supprimé,
seulement désactivé (actif=False). La vérification d'usage peut être faite en route ou ici.
"""

from typing import Sequence

from sqlalchemy.orm import Session

from app.models.acte import Acte
from app.schemas.acte import ActeCreate, ActeUpdate


def create_acte(db: Session, data: ActeCreate) -> Acte:
    """Crée un acte dans la nomenclature (actif=True par défaut)."""
    acte = Acte(
        code=data.code.strip(),
        libelle=data.libelle.strip(),
        duree_minutes=data.duree_minutes,
        taux_horaire_cible=data.taux_horaire_cible,
        categorie=data.categorie,
        actif=True,
    )
    db.add(acte)
    db.flush()
    return acte


def get_acte(db: Session, acte_id: int) -> Acte | None:
    """Retourne l'acte par id ou None."""
    return db.get(Acte, acte_id)


def get_acte_by_code(db: Session, code: str) -> Acte | None:
    """Retourne l'acte par code ou None."""
    return db.query(Acte).filter(Acte.code == code.strip()).first()


def list_actes(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    actif_only: bool = True,
) -> tuple[Sequence[Acte], int]:
    """Liste paginée des actes. actif_only=True n'expose que les actes actifs."""
    q = db.query(Acte)
    if actif_only:
        q = q.filter(Acte.actif == True)
    total = q.count()
    items = q.order_by(Acte.code).offset(skip).limit(limit).all()
    return items, total


def update_acte(db: Session, acte: Acte, data: ActeUpdate) -> Acte:
    """Met à jour l'acte (désactivation possible via actif=False)."""
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if hasattr(acte, key):
            setattr(acte, key, value)
    db.add(acte)
    db.flush()
    return acte
