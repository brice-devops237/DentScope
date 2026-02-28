"""Services Cabinet et Fauteuil (M2)."""

from typing import Sequence

from sqlalchemy.orm import Session

from app.models.cabinet import Cabinet, Fauteuil
from app.schemas.cabinet import (
    CabinetCreate,
    CabinetUpdate,
    FauteuilCreate,
    FauteuilUpdate,
)


def create_cabinet(db: Session, data: CabinetCreate) -> Cabinet:
    cabinet = Cabinet(
        raison_sociale=data.raison_sociale,
        adresse=data.adresse,
        code_postal=data.code_postal,
        ville=data.ville,
        telephone=data.telephone,
        email=data.email,
        siret=data.siret,
        horaires_ouverture=data.horaires_ouverture,
        jours_feries=data.jours_feries,
    )
    db.add(cabinet)
    db.flush()
    return cabinet


def get_cabinet(db: Session, cabinet_id: int) -> Cabinet | None:
    return db.get(Cabinet, cabinet_id)


def list_cabinets(db: Session, skip: int = 0, limit: int = 50) -> tuple[Sequence[Cabinet], int]:
    q = db.query(Cabinet)
    total = q.count()
    items = q.offset(skip).limit(limit).all()
    return items, total


def update_cabinet(db: Session, cabinet: Cabinet, data: CabinetUpdate) -> Cabinet:
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if hasattr(cabinet, key):
            setattr(cabinet, key, value)
    db.add(cabinet)
    db.flush()
    return cabinet


def create_fauteuil(db: Session, data: FauteuilCreate) -> Fauteuil:
    fauteuil = Fauteuil(
        cabinet_id=data.cabinet_id,
        libelle=data.libelle,
        localisation=data.localisation,
    )
    db.add(fauteuil)
    db.flush()
    return fauteuil


def get_fauteuil(db: Session, fauteuil_id: int) -> Fauteuil | None:
    return db.get(Fauteuil, fauteuil_id)


def list_fauteuils(
    db: Session,
    cabinet_id: int | None = None,
    skip: int = 0,
    limit: int = 100,
) -> tuple[Sequence[Fauteuil], int]:
    q = db.query(Fauteuil)
    if cabinet_id is not None:
        q = q.filter(Fauteuil.cabinet_id == cabinet_id)
    total = q.count()
    items = q.offset(skip).limit(limit).all()
    return items, total


def update_fauteuil(db: Session, fauteuil: Fauteuil, data: FauteuilUpdate) -> Fauteuil:
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if hasattr(fauteuil, key):
            setattr(fauteuil, key, value)
    db.add(fauteuil)
    db.flush()
    return fauteuil
