"""Service Export dossier patient (RGPD, transfert confrère)."""

from datetime import date, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy.orm import Session

from app.models.patient import Patient
from app.services.patient_service import get_patient


def _serialize_value(v: Any) -> Any:
    if v is None:
        return None
    if isinstance(v, (date, datetime)):
        return v.isoformat()
    if isinstance(v, Decimal):
        return float(v)
    return v


def export_patient_dossier(db: Session, patient_id: int) -> dict[str, Any] | None:
    """
    Construit un dictionnaire exportable du dossier patient (identité, RDV, actes, devis, paiements, etc.).
    Utilisé pour droit d'accès RGPD et transfert confrère. Retourne None si patient introuvable.
    """
    patient = get_patient(db, patient_id)
    if patient is None:
        return None
    out: dict[str, Any] = {
        "export_date": datetime.now().isoformat(),
        "patient": {
            "id": patient.id,
            "nom": patient.nom,
            "prenom": patient.prenom,
            "date_naissance": _serialize_value(patient.date_naissance),
            "sexe": patient.sexe,
            "adresse": patient.adresse,
            "code_postal": patient.code_postal,
            "ville": patient.ville,
            "telephone": patient.telephone,
            "email": patient.email,
            "nss": patient.nss,
            "mutuelle": patient.mutuelle,
            "numero_adherent": patient.numero_adherent,
            "date_creation": _serialize_value(patient.date_creation),
            "date_derniere_visite": _serialize_value(patient.date_derniere_visite),
            "medecin_traitant": patient.medecin_traitant,
            "allergies": patient.allergies,
            "antecedents": patient.antecedents,
            "consentements": patient.consentements,
        },
        "rendez_vous": [],
        "traitements_realises": [],
        "devis": [],
        "paiements": [],
        "plans_traitement": [],
        "rappels": [],
    }
    for rdv in patient.rendez_vous:
        out["rendez_vous"].append({
            "id": rdv.id,
            "date_debut": _serialize_value(rdv.date_debut),
            "date_fin": _serialize_value(rdv.date_fin),
            "type_creneau": rdv.type_creneau.value if hasattr(rdv.type_creneau, "value") else str(rdv.type_creneau),
            "statut": rdv.statut.value if hasattr(rdv.statut, "value") else str(rdv.statut),
            "actes_prevus": rdv.actes_prevus,
            "notes": rdv.notes,
        })
    for tr in patient.traitements_realises:
        out["traitements_realises"].append({
            "id": tr.id,
            "date_realisation": _serialize_value(tr.date_realisation),
            "duree_reelle_minutes": tr.duree_reelle_minutes,
            "dents": tr.dents,
            "montant": _serialize_value(tr.montant),
            "notes": tr.notes,
        })
    for devis in patient.devis:
        out["devis"].append({
            "id": devis.id,
            "date_creation": _serialize_value(devis.date_creation),
            "statut": devis.statut.value if hasattr(devis.statut, "value") else str(devis.statut),
            "total_ttc": _serialize_value(devis.total_ttc),
        })
    for p in patient.paiements:
        out["paiements"].append({
            "id": p.id,
            "date_paiement": _serialize_value(p.date_paiement),
            "montant": _serialize_value(p.montant),
            "mode": p.mode,
        })
    for plan in patient.plans_traitement:
        out["plans_traitement"].append({
            "id": plan.id,
            "statut": plan.statut.value if hasattr(plan.statut, "value") else str(plan.statut),
        })
    for rappel in patient.rappels:
        out["rappels"].append({
            "id": rappel.id,
            "type_rappel": rappel.type_rappel,
            "date_prevue": _serialize_value(rappel.date_prevue),
            "envoye": rappel.envoye,
        })
    return out
