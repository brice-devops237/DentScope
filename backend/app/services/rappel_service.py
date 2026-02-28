"""Service Rappel (M13)."""

from typing import Sequence

from sqlalchemy.orm import Session

from app.models.rappel import Rappel
from app.schemas.rappel import RappelCreate, RappelUpdate


def create_rappel(db: Session, data: RappelCreate) -> Rappel:
    rappel = Rappel(
        patient_id=data.patient_id,
        type_rappel=data.type_rappel,
        date_prevue=data.date_prevue,
        envoye=data.envoye,
        canal=data.canal,
    )
    db.add(rappel)
    db.flush()
    return rappel


def get_rappel(db: Session, rappel_id: int) -> Rappel | None:
    return db.get(Rappel, rappel_id)


def list_rappels_by_patient(
    db: Session,
    patient_id: int,
    skip: int = 0,
    limit: int = 50,
) -> tuple[Sequence[Rappel], int]:
    q = db.query(Rappel).filter(Rappel.patient_id == patient_id)
    total = q.count()
    items = q.order_by(Rappel.date_prevue.desc()).offset(skip).limit(limit).all()
    return items, total


def update_rappel(db: Session, rappel: Rappel, data: RappelUpdate) -> Rappel:
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if hasattr(rappel, key):
            setattr(rappel, key, value)
    db.add(rappel)
    db.flush()
    return rappel
