"""Service Indicateurs (M14) : CA, taux horaire, impayés, occupation."""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.paiement import Paiement
from app.models.rendez_vous import RendezVous, StatutRdvEnum
from app.models.traitement_realise import TraitementRealise


def get_ca_periode(
    db: Session,
    date_debut: datetime,
    date_fin: datetime,
    praticien_id: int | None = None,
) -> Decimal:
    """Chiffre d'affaires (somme des montants des traitements réalisés) sur la période."""
    q = db.query(func.coalesce(func.sum(TraitementRealise.montant), 0)).filter(
        TraitementRealise.date_realisation >= date_debut,
        TraitementRealise.date_realisation <= date_fin,
    )
    if praticien_id is not None:
        q = q.filter(TraitementRealise.praticien_id == praticien_id)
    return q.scalar() or Decimal(0)


def get_heures_rdv_periode(
    db: Session,
    date_debut: datetime,
    date_fin: datetime,
    praticien_id: int | None = None,
) -> float:
    """Nombre d'heures de RDV (honorés, hors annulés) sur la période."""
    q = db.query(RendezVous).filter(
        RendezVous.date_debut >= date_debut,
        RendezVous.date_fin <= date_fin,
        RendezVous.statut == StatutRdvEnum.honore,
    )
    if praticien_id is not None:
        q = q.filter(RendezVous.praticien_id == praticien_id)
    rdvs = q.all()
    total_seconds = sum(
        (r.date_fin - r.date_debut).total_seconds() for r in rdvs
    )
    return total_seconds / 3600.0


def get_taux_horaire(
    db: Session,
    date_debut: datetime,
    date_fin: datetime,
    praticien_id: int | None = None,
) -> float | None:
    """CA / heures de RDV honorés sur la période. None si aucune heure."""
    heures = get_heures_rdv_periode(db, date_debut, date_fin, praticien_id)
    if heures <= 0:
        return None
    ca = get_ca_periode(db, date_debut, date_fin, praticien_id)
    return float(ca) / heures


def get_impayes(db: Session) -> list[dict]:
    """
    Liste des patients avec solde restant dû (somme traitements réalisés - somme paiements).
    """
    actes = (
        db.query(
            TraitementRealise.patient_id,
            func.coalesce(func.sum(TraitementRealise.montant), 0).label("total_actes"),
        )
        .group_by(TraitementRealise.patient_id)
        .all()
    )
    paiements = (
        db.query(
            Paiement.patient_id,
            func.coalesce(func.sum(Paiement.montant), 0).label("total_paiements"),
        )
        .group_by(Paiement.patient_id)
        .all()
    )
    paiements_map = {p.patient_id: float(p.total_paiements) for p in paiements}
    out = []
    for a in actes:
        total_actes = float(a.total_actes)
        total_paiements = paiements_map.get(a.patient_id, 0.0)
        solde = total_actes - total_paiements
        if solde > 0:
            out.append({
                "patient_id": a.patient_id,
                "total_actes": total_actes,
                "total_paiements": total_paiements,
                "solde": round(solde, 2),
            })
    return out


def get_occupation_periode(
    db: Session,
    date_debut: datetime,
    date_fin: datetime,
    praticien_id: int | None = None,
) -> dict:
    """
    Indicateurs d'occupation : nombre de RDV honorés, heures totales RDV, nombre de patients distincts.
    """
    q = db.query(RendezVous).filter(
        RendezVous.date_debut >= date_debut,
        RendezVous.date_fin <= date_fin,
        RendezVous.statut == StatutRdvEnum.honore,
    )
    if praticien_id is not None:
        q = q.filter(RendezVous.praticien_id == praticien_id)
    rdvs = q.all()
    nb_rdv = len(rdvs)
    heures = sum((r.date_fin - r.date_debut).total_seconds() for r in rdvs) / 3600.0
    patients = len(set(r.patient_id for r in rdvs))
    return {
        "nb_rdv_honores": nb_rdv,
        "heures_rdv": round(heures, 2),
        "nb_patients_distincts": patients,
    }
