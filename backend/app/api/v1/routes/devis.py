"""
Routes Devis : création, lecture, mise à jour.

GET    /devis            : liste par patient (query: patient_id).
GET    /devis/{id}       : détail avec lignes.
POST   /devis            : création avec lignes.
PATCH  /devis/{id}       : mise à jour en-tête (statut, totaux).
"""

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.dependencies import CurrentUser, SessionDep
from app.schemas.common import PaginationParams, paginated
from app.schemas.devis import DevisCreate, DevisResponse, DevisUpdate
from app.services.devis_service import create_devis, get_devis, list_devis_by_patient, update_devis

router = APIRouter(prefix="/devis", tags=["devis"])


@router.get("", response_model=dict)
def list_devis(
    db: SessionDep,
    current_user: CurrentUser,
    patient_id: int,
    params: PaginationParams = Depends(),
):
    """Liste des devis d'un patient."""
    items, total = list_devis_by_patient(db, patient_id, skip=params.skip, limit=params.limit)
    return paginated(
        [DevisResponse.model_validate(d) for d in items],
        total,
        params.skip,
        params.limit,
    )


@router.get("/{devis_id}", response_model=DevisResponse)
def get_devis_by_id(devis_id: int, db: SessionDep, current_user: CurrentUser):
    """Détail d'un devis avec ses lignes."""
    devis = get_devis(db, devis_id)
    if devis is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Devis introuvable")
    return DevisResponse.model_validate(devis)


@router.post("", response_model=DevisResponse, status_code=status.HTTP_201_CREATED)
def create_devis_route(data: DevisCreate, db: SessionDep, current_user: CurrentUser):
    """Création d'un devis avec lignes (totaux calculés si non fournis)."""
    devis = create_devis(db, data, utilisateur_id=current_user.id)
    return DevisResponse.model_validate(devis)


@router.patch("/{devis_id}", response_model=DevisResponse)
def update_devis_route(
    devis_id: int,
    data: DevisUpdate,
    db: SessionDep,
    current_user: CurrentUser,
):
    """Mise à jour de l'en-tête du devis."""
    devis = get_devis(db, devis_id)
    if devis is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Devis introuvable")
    devis = update_devis(db, devis, data, utilisateur_id=current_user.id)
    return DevisResponse.model_validate(devis)
