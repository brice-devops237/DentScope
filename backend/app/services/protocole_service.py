"""Service Protocole (M16)."""

from typing import Sequence

from sqlalchemy.orm import Session

from app.models.protocole import Protocole
from app.schemas.protocole import ProtocoleCreate, ProtocoleUpdate


def create_protocole(db: Session, data: ProtocoleCreate) -> Protocole:
    protocole = Protocole(
        nom=data.nom,
        categorie=data.categorie,
        contenu=data.contenu,
        version=data.version,
    )
    db.add(protocole)
    db.flush()
    return protocole


def get_protocole(db: Session, protocole_id: int) -> Protocole | None:
    return db.get(Protocole, protocole_id)


def list_protocoles(
    db: Session,
    categorie: str | None = None,
    skip: int = 0,
    limit: int = 100,
) -> tuple[Sequence[Protocole], int]:
    q = db.query(Protocole)
    if categorie:
        q = q.filter(Protocole.categorie == categorie)
    total = q.count()
    items = q.order_by(Protocole.nom).offset(skip).limit(limit).all()
    return items, total


def update_protocole(db: Session, protocole: Protocole, data: ProtocoleUpdate) -> Protocole:
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if hasattr(protocole, key):
            setattr(protocole, key, value)
    db.add(protocole)
    db.flush()
    return protocole
