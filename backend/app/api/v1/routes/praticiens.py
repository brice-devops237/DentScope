"""Routes Praticiens."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.dependencies import CurrentUser, SessionDep
from app.schemas.common import PaginationParams, paginated
from app.schemas.praticien import PraticienCreate, PraticienResponse, PraticienUpdate
from app.services.praticien_service import (
    create_praticien,
    get_praticien,
    list_praticiens,
    update_praticien,
)

router = APIRouter(prefix="/praticiens", tags=["praticiens"])


@router.get("", response_model=dict)
def list_praticiens_route(db: SessionDep, current_user: CurrentUser, params: PaginationParams = Depends()):
    items, total = list_praticiens(db, skip=params.skip, limit=params.limit)
    return paginated([PraticienResponse.model_validate(p) for p in items], total, params.skip, params.limit)


@router.get("/{praticien_id}", response_model=PraticienResponse)
def get_praticien_route(praticien_id: int, db: SessionDep, current_user: CurrentUser):
    praticien = get_praticien(db, praticien_id)
    if praticien is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Praticien introuvable")
    return PraticienResponse.model_validate(praticien)


@router.post("", response_model=PraticienResponse, status_code=status.HTTP_201_CREATED)
def create_praticien_route(data: PraticienCreate, db: SessionDep, current_user: CurrentUser):
    return PraticienResponse.model_validate(create_praticien(db, data))


@router.patch("/{praticien_id}", response_model=PraticienResponse)
def update_praticien_route(
    praticien_id: int,
    data: PraticienUpdate,
    db: SessionDep,
    current_user: CurrentUser,
):
    praticien = get_praticien(db, praticien_id)
    if praticien is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Praticien introuvable")
    return PraticienResponse.model_validate(update_praticien(db, praticien, data))
