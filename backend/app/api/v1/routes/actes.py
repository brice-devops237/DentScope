"""
Routes Acte : CRUD nomenclature.

GET    /actes       : liste paginée (actif_only par défaut).
GET    /actes/{id}  : détail.
POST   /actes       : création.
PATCH  /actes/{id}  : mise à jour (désactivation via actif=False).
"""

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.dependencies import CurrentUser, SessionDep
from app.schemas.acte import ActeCreate, ActeResponse, ActeUpdate
from app.schemas.common import PaginationParams, paginated
from app.services.acte_service import create_acte, get_acte, list_actes, update_acte

router = APIRouter(prefix="/actes", tags=["actes"])


@router.get("", response_model=dict)
def list_actes_route(
    db: SessionDep,
    current_user: CurrentUser,
    params: PaginationParams = Depends(),
    actif_only: bool = True,
):
    """Liste paginée des actes de la nomenclature."""
    items, total = list_actes(db, skip=params.skip, limit=params.limit, actif_only=actif_only)
    return paginated(
        [ActeResponse.model_validate(a) for a in items],
        total,
        params.skip,
        params.limit,
    )


@router.get("/{acte_id}", response_model=ActeResponse)
def get_acte_by_id(acte_id: int, db: SessionDep, current_user: CurrentUser):
    """Détail d'un acte."""
    acte = get_acte(db, acte_id)
    if acte is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Acte introuvable")
    return ActeResponse.model_validate(acte)


@router.post("", response_model=ActeResponse, status_code=status.HTTP_201_CREATED)
def create_acte_route(data: ActeCreate, db: SessionDep, current_user: CurrentUser):
    """Création d'un acte dans la nomenclature."""
    acte = create_acte(db, data)
    return ActeResponse.model_validate(acte)


@router.patch("/{acte_id}", response_model=ActeResponse)
def update_acte_route(
    acte_id: int,
    data: ActeUpdate,
    db: SessionDep,
    current_user: CurrentUser,
):
    """Mise à jour (désactivation possible via actif=False)."""
    acte = get_acte(db, acte_id)
    if acte is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Acte introuvable")
    acte = update_acte(db, acte, data)
    return ActeResponse.model_validate(acte)
