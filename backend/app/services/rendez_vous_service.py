"""
Service RendezVous : création, mise à jour, annulation.

Règles métier (DOCUMENT-SYSTEME M8) :
- Pas de suppression physique : annulation = statut annule + motif.
- Durée en multiple de 10 min (contrôle optionnel côté validation Pydantic ou ici).
- Chevauchement : à vérifier en base (pas deux RDV même créneau même praticien).
"""

from datetime import datetime
from typing import Sequence

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.models.rendez_vous import RendezVous, StatutRdvEnum
from app.schemas.rendez_vous import RendezVousCreate, RendezVousUpdate, RendezVousAnnulation
from app.services.audit_service import log_action


def check_creneau_disponible(
    db: Session,
    praticien_id: int,
    date_debut: datetime,
    date_fin: datetime,
    fauteuil_id: int | None = None,
    exclude_rdv_id: int | None = None,
) -> bool:
    """
    Retourne True si le créneau ne chevauche aucun RDV existant (hors annulés) pour ce praticien.
    """
    q = db.query(RendezVous).filter(
        RendezVous.praticien_id == praticien_id,
        RendezVous.statut != StatutRdvEnum.annule,
        RendezVous.date_debut < date_fin,
        RendezVous.date_fin > date_debut,
    )
    if exclude_rdv_id is not None:
        q = q.filter(RendezVous.id != exclude_rdv_id)
    if fauteuil_id is not None:
        q = q.filter(
            or_(RendezVous.fauteuil_id.is_(None), RendezVous.fauteuil_id == fauteuil_id)
        )
    return q.count() == 0


def create_rendez_vous(db: Session, data: RendezVousCreate) -> RendezVous:
    """Crée un RDV avec statut prevu. Lève ValueError si le créneau chevauche un autre RDV."""
    if not check_creneau_disponible(
        db, data.praticien_id, data.date_debut, data.date_fin, fauteuil_id=data.fauteuil_id
    ):
        raise ValueError("Ce créneau chevauche un autre rendez-vous pour ce praticien ou ce fauteuil")
    rdv = RendezVous(
        patient_id=data.patient_id,
        praticien_id=data.praticien_id,
        fauteuil_id=data.fauteuil_id,
        date_debut=data.date_debut,
        date_fin=data.date_fin,
        type_creneau=data.type_creneau,
        actes_prevus=data.actes_prevus,
        dents_concernees=data.dents_concernees,
        presence_assistante=data.presence_assistante,
        statut=StatutRdvEnum.prevu,
        notes=data.notes,
    )
    db.add(rdv)
    db.flush()
    return rdv


def get_rendez_vous(db: Session, rdv_id: int) -> RendezVous | None:
    """Retourne le RDV par id ou None."""
    return db.get(RendezVous, rdv_id)


def get_rendez_vous_by_praticien_and_period(
    db: Session,
    praticien_id: int,
    date_debut: datetime,
    date_fin: datetime,
    skip: int = 0,
    limit: int = 100,
) -> tuple[Sequence[RendezVous], int]:
    """Liste des RDV d'un praticien sur une période (pour agenda). Retourne (liste, total)."""
    q = (
        db.query(RendezVous)
        .filter(
            RendezVous.praticien_id == praticien_id,
            RendezVous.date_debut >= date_debut,
            RendezVous.date_fin <= date_fin,
        )
    )
    total = q.count()
    items = q.order_by(RendezVous.date_debut).offset(skip).limit(limit).all()
    return items, total


def update_rendez_vous(db: Session, rdv: RendezVous, data: RendezVousUpdate) -> RendezVous:
    """Met à jour les champs fournis. Lève ValueError si les nouvelles dates chevauchent un autre RDV."""
    update_data = data.model_dump(exclude_unset=True)
    date_debut = update_data.get("date_debut", rdv.date_debut)
    date_fin = update_data.get("date_fin", rdv.date_fin)
    if "date_debut" in update_data or "date_fin" in update_data:
        if not check_creneau_disponible(
            db,
            rdv.praticien_id,
            date_debut,
            date_fin,
            fauteuil_id=rdv.fauteuil_id,
            exclude_rdv_id=rdv.id,
        ):
            raise ValueError("Ce créneau chevauche un autre rendez-vous pour ce praticien ou ce fauteuil")
    for key, value in update_data.items():
        if hasattr(rdv, key):
            setattr(rdv, key, value)
    db.add(rdv)
    db.flush()
    return rdv


def annuler_rendez_vous(
    db: Session,
    rdv: RendezVous,
    data: RendezVousAnnulation,
    utilisateur_id: int | None = None,
) -> RendezVous:
    """
    Annule le RDV : statut = annule, motif enregistré. Pas de suppression en base.
    Conforme règle métier : un RDV ne peut pas être supprimé, seulement annulé.
    """
    rdv.statut = StatutRdvEnum.annule
    rdv.motif_annulation = data.motif_annulation.strip()
    db.add(rdv)
    db.flush()
    log_action(
        db,
        utilisateur_id=utilisateur_id,
        action="annuler",
        table_concernée="rendez_vous",
        enregistrement_id=rdv.id,
        nouvelle_valeur=data.motif_annulation.strip()[:200],
    )
    return rdv
