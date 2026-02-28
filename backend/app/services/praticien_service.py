"""Service Praticien (extension Utilisateur)."""

from typing import Sequence

from sqlalchemy.orm import Session

from app.models.utilisateur import Praticien
from app.schemas.praticien import PraticienCreate, PraticienUpdate


def create_praticien(db: Session, data: PraticienCreate) -> Praticien:
    praticien = Praticien(
        utilisateur_id=data.utilisateur_id,
        rpps=data.rpps,
        specialites=data.specialites,
        plages_urgences_par_jour=data.plages_urgences_par_jour,
        taux_horaire_cible=data.taux_horaire_cible,
    )
    db.add(praticien)
    db.flush()
    return praticien


def get_praticien(db: Session, praticien_id: int) -> Praticien | None:
    return db.get(Praticien, praticien_id)


def list_praticiens(db: Session, skip: int = 0, limit: int = 50) -> tuple[Sequence[Praticien], int]:
    q = db.query(Praticien)
    total = q.count()
    items = q.offset(skip).limit(limit).all()
    return items, total


def update_praticien(db: Session, praticien: Praticien, data: PraticienUpdate) -> Praticien:
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if hasattr(praticien, key):
            setattr(praticien, key, value)
    db.add(praticien)
    db.flush()
    return praticien
