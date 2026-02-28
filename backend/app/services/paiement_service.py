"""
Service Paiement et TraitementRealise.

Paiement : enregistrement des encaissements. Pas de suppression (contre-passation à implémenter si besoin).
TraitementRealise : saisie des actes réalisés (M10) ; traçabilité côté droit (praticien/admin) en route.
"""

from datetime import datetime
from decimal import Decimal
from typing import Sequence

from sqlalchemy.orm import Session

from app.models.paiement import Paiement
from app.models.traitement_realise import TraitementRealise
from app.schemas.paiement import PaiementCreate, TraitementRealiseCreate
from app.services.audit_service import log_action


def create_paiement(
    db: Session,
    data: PaiementCreate,
    utilisateur_id: int | None = None,
) -> Paiement:
    """Enregistre un encaissement. mode (enum) est persisté en chaîne."""
    mode_str = data.mode.value if hasattr(data.mode, "value") else str(data.mode)
    paiement = Paiement(
        patient_id=data.patient_id,
        date_paiement=data.date_paiement,
        montant=data.montant,
        mode=mode_str,
        reference=data.reference,
    )
    db.add(paiement)
    db.flush()
    log_action(
        db,
        utilisateur_id=utilisateur_id,
        action="create",
        table_concernée="paiements",
        enregistrement_id=paiement.id,
    )
    return paiement


def contrepasser_paiement(
    db: Session,
    paiement_id: int,
    motif: str,
    utilisateur_id: int | None = None,
) -> Paiement | None:
    """
    Contre-passe un paiement : crée un mouvement inverse (montant négatif), sans supprimer l'original.
    Retourne le nouveau paiement ou None si le paiement source est introuvable.
    """
    from datetime import UTC
    original = db.get(Paiement, paiement_id)
    if original is None:
        return None
    nouveau = Paiement(
        patient_id=original.patient_id,
        date_paiement=datetime.now(UTC),
        montant=-original.montant,
        mode=original.mode,
        reference=f"Contre-passation: {motif[:80]}" if motif else "Contre-passation",
        paiement_contrepassant_id=original.id,
    )
    db.add(nouveau)
    db.flush()
    log_action(
        db,
        utilisateur_id=utilisateur_id,
        action="contrepasser",
        table_concernée="paiements",
        enregistrement_id=nouveau.id,
        ancienne_valeur=str(original.id),
    )
    return nouveau


def get_paiements_by_patient(
    db: Session,
    patient_id: int,
    skip: int = 0,
    limit: int = 50,
) -> tuple[Sequence[Paiement], int]:
    """Liste des paiements d'un patient."""
    q = db.query(Paiement).filter(Paiement.patient_id == patient_id)
    total = q.count()
    items = q.order_by(Paiement.date_paiement.desc()).offset(skip).limit(limit).all()
    return items, total


def create_traitement_realise(db: Session, data: TraitementRealiseCreate) -> TraitementRealise:
    """Enregistre un acte réalisé (lien patient, acte, praticien, montants)."""
    tr = TraitementRealise(
        patient_id=data.patient_id,
        acte_id=data.acte_id,
        praticien_id=data.praticien_id,
        date_realisation=data.date_realisation,
        duree_reelle_minutes=data.duree_reelle_minutes,
        dents=data.dents,
        montant=data.montant,
        rembourse_secu=data.rembourse_secu,
        rembourse_mutuelle=data.rembourse_mutuelle,
        notes=data.notes,
    )
    db.add(tr)
    db.flush()
    return tr


def get_traitements_by_patient(
    db: Session,
    patient_id: int,
    skip: int = 0,
    limit: int = 100,
) -> tuple[Sequence[TraitementRealise], int]:
    """Liste des traitements réalisés pour un patient."""
    q = db.query(TraitementRealise).filter(TraitementRealise.patient_id == patient_id)
    total = q.count()
    items = q.order_by(TraitementRealise.date_realisation.desc()).offset(skip).limit(limit).all()
    return items, total
