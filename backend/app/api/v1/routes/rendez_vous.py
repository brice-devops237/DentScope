"""
Routes RendezVous : CRUD et annulation.

GET    /rendez-vous           : liste (filtres praticien, période).
GET    /rendez-vous/{id}     : détail.
POST   /rendez-vous          : création.
PATCH  /rendez-vous/{id}     : mise à jour (statut, rappels, etc.).
POST   /rendez-vous/{id}/annuler : annulation (statut + motif, pas de suppression).
"""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.core.dependencies import CurrentUser, SessionDep
from app.schemas.common import PaginationParams, paginated
from app.schemas.rendez_vous import (
    RendezVousAnnulation,
    RendezVousCreate,
    RendezVousResponse,
    RendezVousUpdate,
)
from app.services.rendez_vous_service import (
    annuler_rendez_vous,
    create_rendez_vous,
    get_rendez_vous,
    get_rendez_vous_by_praticien_and_period,
    update_rendez_vous,
)

router = APIRouter(prefix="/rendez-vous", tags=["rendez-vous"])


@router.get("", response_model=dict)
def list_rendez_vous(
    db: SessionDep,
    current_user: CurrentUser,
    praticien_id: Annotated[int, Query(description="Filtre par praticien")],
    date_debut: Annotated[datetime, Query(description="Début de période")],
    date_fin: Annotated[datetime, Query(description="Fin de période")],
    skip: int = 0,
    limit: int = 100,
):
    """Liste des RDV d'un praticien sur une période (agenda)."""
    items, total = get_rendez_vous_by_praticien_and_period(
        db, praticien_id, date_debut, date_fin, skip=skip, limit=limit
    )
    return paginated(
        [RendezVousResponse.model_validate(r) for r in items],
        total,
        skip,
        limit,
    )


@router.get("/{rdv_id}", response_model=RendezVousResponse)
def get_rdv_by_id(rdv_id: int, db: SessionDep, current_user: CurrentUser):
    """Détail d'un RDV."""
    rdv = get_rendez_vous(db, rdv_id)
    if rdv is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rendez-vous introuvable")
    return RendezVousResponse.model_validate(rdv)


@router.post("", response_model=RendezVousResponse, status_code=status.HTTP_201_CREATED)
def create_rdv(data: RendezVousCreate, db: SessionDep, current_user: CurrentUser):
    """Création d'un RDV (statut = prevu). Durée 10 min, pas de chevauchement."""
    try:
        rdv = create_rendez_vous(db, data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return RendezVousResponse.model_validate(rdv)


@router.patch("/{rdv_id}", response_model=RendezVousResponse)
def update_rdv(
    rdv_id: int,
    data: RendezVousUpdate,
    db: SessionDep,
    current_user: CurrentUser,
):
    """Mise à jour partielle (statut, dates, rappels). Refuse si créneau en chevauchement."""
    rdv = get_rendez_vous(db, rdv_id)
    if rdv is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rendez-vous introuvable")
    try:
        rdv = update_rendez_vous(db, rdv, data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return RendezVousResponse.model_validate(rdv)


@router.post("/{rdv_id}/annuler", response_model=RendezVousResponse)
def annuler_rdv(
    rdv_id: int,
    data: RendezVousAnnulation,
    db: SessionDep,
    current_user: CurrentUser,
):
    """Annule le RDV (statut = annule, motif enregistré). Pas de suppression en base."""
    rdv = get_rendez_vous(db, rdv_id)
    if rdv is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rendez-vous introuvable")
    rdv = annuler_rendez_vous(db, rdv, data, utilisateur_id=current_user.id)
    return RendezVousResponse.model_validate(rdv)
