"""
Service Patient : CRUD et traçabilité.

- Création : date_creation par défaut = aujourd'hui si non fournie ; created_by = utilisateur courant.
- Mise à jour : audit log sur les champs sensibles (identité, médical) selon politique.
- Pas de suppression physique : actif=False ou anonymisation (règle métier DOCUMENT-SYSTEME).
"""

from datetime import date, datetime
from typing import Sequence

from sqlalchemy.orm import Session

from app.models.patient import Patient
from app.schemas.patient import PatientCreate, PatientUpdate
from app.services.audit_service import log_action


def create_patient(
    db: Session,
    data: PatientCreate,
    created_by: int | None = None,
) -> Patient:
    """
    Crée un patient. date_creation = data.date_creation ou aujourd'hui.
    created_by enregistré pour traçabilité.
    """
    date_creation = data.date_creation or date.today()
    patient = Patient(
        nom=data.nom.strip(),
        prenom=data.prenom.strip(),
        civilite=getattr(data, "civilite", None),
        date_naissance=data.date_naissance,
        sexe=data.sexe,
        lieu_naissance=getattr(data, "lieu_naissance", None),
        nationalite=getattr(data, "nationalite", None),
        adresse=data.adresse,
        code_postal=data.code_postal,
        ville=data.ville,
        telephone=data.telephone,
        email=data.email,
        nss=data.nss,
        mutuelle=data.mutuelle,
        numero_adherent=data.numero_adherent,
        date_creation=date_creation,
        medecin_traitant=data.medecin_traitant,
        allergies=data.allergies,
        antecedents=data.antecedents,
        consentements=data.consentements,
        created_by=created_by,
        actif=True,
        titulaire_id=getattr(data, "titulaire_id", None),
        memo=getattr(data, "memo", None),
    )
    db.add(patient)
    db.flush()
    log_action(
        db,
        utilisateur_id=created_by,
        action="create",
        table_concernée="patients",
        enregistrement_id=patient.id,
    )
    return patient


def get_patient(db: Session, patient_id: int) -> Patient | None:
    """Retourne le patient par id ou None."""
    return db.get(Patient, patient_id)


def get_patients(
    db: Session,
    skip: int = 0,
    limit: int = 50,
    actif_only: bool = True,
    since: datetime | None = None,
) -> tuple[Sequence[Patient], int]:
    """
    Liste paginée des patients. actif_only=True exclut les patients désactivés.
    since : uniquement les patients modifiés après cette date (sync).
    """
    q = db.query(Patient)
    if actif_only:
        q = q.filter(Patient.actif == True)
    if since is not None:
        q = q.filter(Patient.updated_at >= since)
    total = q.count()
    items = q.order_by(Patient.updated_at.desc()).offset(skip).limit(limit).all()
    return items, total


def update_patient(
    db: Session,
    patient: Patient,
    data: PatientUpdate,
    utilisateur_id: int | None = None,
) -> Patient:
    """
    Met à jour le patient avec les champs fournis. Enregistre une entrée d'audit
    pour les modifications (table patients, enregistrement_id = patient.id).
    """
    update_data = data.model_dump(exclude_unset=True)
    if not update_data:
        return patient
    for key, value in update_data.items():
        if hasattr(patient, key):
            setattr(patient, key, value)
    db.add(patient)
    db.flush()
    log_action(
        db,
        utilisateur_id=utilisateur_id,
        action="update",
        table_concernée="patients",
        enregistrement_id=patient.id,
    )
    return patient
