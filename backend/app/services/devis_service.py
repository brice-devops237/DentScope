"""
Service Devis : création avec lignes, mise à jour.

Tarifs des lignes figés à la création (pas de mise à jour rétroactive des devis envoyés).
total_ttc et reste_a_charge_estime peuvent être calculés à la création ou saisis.
"""

from decimal import Decimal
from typing import Sequence

from sqlalchemy.orm import Session

from app.models.devis import Devis, LigneDevis
from app.schemas.devis import DevisCreate, DevisUpdate, LigneDevisCreate
from app.services.audit_service import log_action


def create_devis(
    db: Session,
    data: DevisCreate,
    utilisateur_id: int | None = None,
) -> Devis:
    """
    Crée un devis et ses lignes. Les totaux peuvent être fournis ou calculés
    (somme des lignes). Ici on persiste tels quels si fournis.
    """
    devis = Devis(
        patient_id=data.patient_id,
        praticien_id=data.praticien_id,
        date_creation=data.date_creation,
        date_validite=data.date_validite,
        total_ttc=data.total_ttc,
        reste_a_charge_estime=data.reste_a_charge_estime,
        statut=data.statut,
    )
    db.add(devis)
    db.flush()
    for line in data.lignes:
        lig = LigneDevis(
            devis_id=devis.id,
            acte_id=line.acte_id,
            libelle=line.libelle,
            quantite=line.quantite,
            prix_unitaire=line.prix_unitaire,
            dents=line.dents,
        )
        db.add(lig)
    db.flush()
    if data.total_ttc is None and data.lignes:
        devis.total_ttc = sum(
            (line.quantite * line.prix_unitaire for line in data.lignes),
            Decimal(0),
        )
        db.add(devis)
        db.flush()
    log_action(
        db,
        utilisateur_id=utilisateur_id,
        action="create",
        table_concernée="devis",
        enregistrement_id=devis.id,
    )
    return devis


def get_devis(db: Session, devis_id: int) -> Devis | None:
    """Retourne le devis par id (avec lignes chargées)."""
    return db.get(Devis, devis_id)


def list_devis_by_patient(
    db: Session,
    patient_id: int,
    skip: int = 0,
    limit: int = 50,
) -> tuple[Sequence[Devis], int]:
    """Liste des devis d'un patient."""
    q = db.query(Devis).filter(Devis.patient_id == patient_id)
    total = q.count()
    items = q.order_by(Devis.date_creation.desc()).offset(skip).limit(limit).all()
    return items, total


def update_devis(
    db: Session,
    devis: Devis,
    data: DevisUpdate,
    utilisateur_id: int | None = None,
) -> Devis:
    """Met à jour l'en-tête du devis (statut, dates, totaux). Ne modifie pas les lignes existantes."""
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if hasattr(devis, key):
            setattr(devis, key, value)
    db.add(devis)
    db.flush()
    log_action(
        db,
        utilisateur_id=utilisateur_id,
        action="update",
        table_concernée="devis",
        enregistrement_id=devis.id,
    )
    return devis
