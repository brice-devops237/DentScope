"""
Routes Patient : CRUD dossier patient.

GET    /patients         : liste paginée (query: skip, limit, actif_only, since).
GET    /patients/{id}     : détail d'un patient.
POST   /patients         : création (created_by = utilisateur courant).
PATCH  /patients/{id}    : mise à jour partielle (audit log côté service).
"""

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.dependencies import CurrentUser, SessionDep
from app.schemas.common import PaginationParams, paginated
from app.schemas.patient import PatientCreate, PatientResponse, PatientUpdate
from app.services.patient_service import create_patient, get_patient, get_patients, update_patient

router = APIRouter(prefix="/patients", tags=["patients"])


@router.get("", response_model=dict)
def list_patients(
    db: SessionDep,
    current_user: CurrentUser,
    params: PaginationParams = Depends(),
    actif_only: bool = True,
    since: datetime | None = None,
):
    """Liste paginée des patients. since : sync, uniquement modifiés après cette date."""
    items, total = get_patients(
        db, skip=params.skip, limit=params.limit, actif_only=actif_only, since=since
    )
    return paginated(
        [PatientResponse.model_validate(p) for p in items],
        total,
        params.skip,
        params.limit,
    )


@router.get("/{patient_id}", response_model=PatientResponse)
def get_patient_by_id(patient_id: int, db: SessionDep, current_user: CurrentUser):
    """Détail d'un patient par id."""
    patient = get_patient(db, patient_id)
    if patient is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient introuvable")
    return PatientResponse.model_validate(patient)


@router.post("", response_model=PatientResponse, status_code=status.HTTP_201_CREATED)
def create_patient_route(data: PatientCreate, db: SessionDep, current_user: CurrentUser):
    """Création d'un patient (created_by = utilisateur courant)."""
    patient = create_patient(db, data, created_by=current_user.id)
    return PatientResponse.model_validate(patient)


@router.patch("/{patient_id}", response_model=PatientResponse)
def update_patient_route(
    patient_id: int,
    data: PatientUpdate,
    db: SessionDep,
    current_user: CurrentUser,
):
    """Mise à jour partielle du patient (traçabilité dans audit log)."""
    patient = get_patient(db, patient_id)
    if patient is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient introuvable")
    patient = update_patient(db, patient, data, utilisateur_id=current_user.id)
    return PatientResponse.model_validate(patient)
