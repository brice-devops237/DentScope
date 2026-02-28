"""Routes Cabinet et Fauteuil (M2)."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.dependencies import CurrentUser, SessionDep
from app.schemas.cabinet import (
    CabinetCreate,
    CabinetResponse,
    CabinetUpdate,
    FauteuilCreate,
    FauteuilResponse,
    FauteuilUpdate,
)
from app.schemas.common import PaginationParams, paginated
from app.services.cabinet_service import (
    create_cabinet,
    create_fauteuil,
    get_cabinet,
    get_fauteuil,
    list_cabinets,
    list_fauteuils,
    update_cabinet,
    update_fauteuil,
)

router = APIRouter(prefix="/cabinets", tags=["cabinets"])


@router.get("", response_model=dict)
def list_cabinets_route(db: SessionDep, current_user: CurrentUser, params: PaginationParams = Depends()):
    items, total = list_cabinets(db, skip=params.skip, limit=params.limit)
    return paginated([CabinetResponse.model_validate(c) for c in items], total, params.skip, params.limit)


@router.get("/fauteuils/{fauteuil_id}", response_model=FauteuilResponse)
def get_fauteuil_route(fauteuil_id: int, db: SessionDep, current_user: CurrentUser):
    fauteuil = get_fauteuil(db, fauteuil_id)
    if fauteuil is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Fauteuil introuvable")
    return FauteuilResponse.model_validate(fauteuil)


@router.patch("/fauteuils/{fauteuil_id}", response_model=FauteuilResponse)
def update_fauteuil_route(fauteuil_id: int, data: FauteuilUpdate, db: SessionDep, current_user: CurrentUser):
    fauteuil = get_fauteuil(db, fauteuil_id)
    if fauteuil is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Fauteuil introuvable")
    return FauteuilResponse.model_validate(update_fauteuil(db, fauteuil, data))


@router.get("/{cabinet_id}", response_model=CabinetResponse)
def get_cabinet_route(cabinet_id: int, db: SessionDep, current_user: CurrentUser):
    cabinet = get_cabinet(db, cabinet_id)
    if cabinet is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cabinet introuvable")
    return CabinetResponse.model_validate(cabinet)


@router.post("", response_model=CabinetResponse, status_code=status.HTTP_201_CREATED)
def create_cabinet_route(data: CabinetCreate, db: SessionDep, current_user: CurrentUser):
    return CabinetResponse.model_validate(create_cabinet(db, data))


@router.patch("/{cabinet_id}", response_model=CabinetResponse)
def update_cabinet_route(cabinet_id: int, data: CabinetUpdate, db: SessionDep, current_user: CurrentUser):
    cabinet = get_cabinet(db, cabinet_id)
    if cabinet is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cabinet introuvable")
    return CabinetResponse.model_validate(update_cabinet(db, cabinet, data))


# Fauteuils
@router.get("/{cabinet_id}/fauteuils", response_model=dict)
def list_fauteuils_route(
    cabinet_id: int,
    db: SessionDep,
    current_user: CurrentUser,
    params: PaginationParams = Depends(),
):
    cabinet = get_cabinet(db, cabinet_id)
    if cabinet is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cabinet introuvable")
    items, total = list_fauteuils(db, cabinet_id=cabinet_id, skip=params.skip, limit=params.limit)
    return paginated([FauteuilResponse.model_validate(f) for f in items], total, params.skip, params.limit)


@router.post("/{cabinet_id}/fauteuils", response_model=FauteuilResponse, status_code=status.HTTP_201_CREATED)
def create_fauteuil_route(cabinet_id: int, data: FauteuilCreate, db: SessionDep, current_user: CurrentUser):
    if get_cabinet(db, cabinet_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cabinet introuvable")
    if data.cabinet_id != cabinet_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="cabinet_id incohérent")
    return FauteuilResponse.model_validate(create_fauteuil(db, data))
