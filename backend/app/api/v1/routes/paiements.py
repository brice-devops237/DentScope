"""
Routes Paiement et Traitement réalisé.

Paiements :
  GET    /paiements           : liste par patient (query: patient_id).
  POST   /paiements           : enregistrement d'un encaissement.

Traitements réalisés (M10) :
  GET    /traitements-realises : liste par patient (query: patient_id).
  POST   /traitements-realises : saisie d'un acte réalisé.
"""

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.dependencies import CurrentUser, SessionDep
from app.schemas.common import PaginationParams, paginated
from app.schemas.paiement import (
    ContrePassationRequest,
    PaiementCreate,
    PaiementResponse,
    TraitementRealiseCreate,
    TraitementRealiseResponse,
)
from app.services.paiement_service import (
    contrepasser_paiement,
    create_paiement,
    create_traitement_realise,
    get_paiements_by_patient,
    get_traitements_by_patient,
)

router = APIRouter(prefix="/paiements", tags=["paiements"])


@router.get("", response_model=dict)
def list_paiements(
    db: SessionDep,
    current_user: CurrentUser,
    patient_id: int,
    params: PaginationParams = Depends(),
):
    """Liste des paiements d'un patient."""
    items, total = get_paiements_by_patient(db, patient_id, skip=params.skip, limit=params.limit)
    return paginated(
        [PaiementResponse.model_validate(p) for p in items],
        total,
        params.skip,
        params.limit,
    )


@router.post("", response_model=PaiementResponse, status_code=status.HTTP_201_CREATED)
def create_paiement_route(data: PaiementCreate, db: SessionDep, current_user: CurrentUser):
    """Enregistrement d'un encaissement. Contre-passation via POST /paiements/{id}/contrepasser."""
    paiement = create_paiement(db, data, utilisateur_id=current_user.id)
    return PaiementResponse.model_validate(paiement)


@router.post("/{paiement_id}/contrepasser", response_model=PaiementResponse, status_code=status.HTTP_201_CREATED)
def contrepasser_route(
    paiement_id: int,
    data: ContrePassationRequest,
    db: SessionDep,
    current_user: CurrentUser,
):
    """Contre-passe un paiement (mouvement inverse, pas de suppression)."""
    nouveau = contrepasser_paiement(db, paiement_id, data.motif, utilisateur_id=current_user.id)
    if nouveau is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Paiement introuvable")
    return PaiementResponse.model_validate(nouveau)


# Sous-route traitements réalisés
@router.get("/traitements-realises", response_model=dict)
def list_traitements_realises(
    db: SessionDep,
    current_user: CurrentUser,
    patient_id: int,
    params: PaginationParams = Depends(),
):
    """Liste des actes réalisés pour un patient."""
    items, total = get_traitements_by_patient(db, patient_id, skip=params.skip, limit=params.limit)
    return paginated(
        [TraitementRealiseResponse.model_validate(t) for t in items],
        total,
        params.skip,
        params.limit,
    )


@router.post("/traitements-realises", response_model=TraitementRealiseResponse, status_code=status.HTTP_201_CREATED)
def create_traitement_realise_route(data: TraitementRealiseCreate, db: SessionDep, current_user: CurrentUser):
    """Saisie d'un acte réalisé (M10 – feuilles de soins, attestations)."""
    tr = create_traitement_realise(db, data)
    return TraitementRealiseResponse.model_validate(tr)
