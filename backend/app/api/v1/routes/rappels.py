"""Routes Rappels (M13)."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.dependencies import CurrentUser, SessionDep
from app.schemas.common import PaginationParams, paginated
from app.schemas.rappel import RappelCreate, RappelResponse, RappelUpdate
from app.services.rappel_service import (
    create_rappel,
    get_rappel,
    list_rappels_by_patient,
    update_rappel,
)

router = APIRouter(prefix="/rappels", tags=["rappels"])


@router.get("", response_model=dict)
def list_rappels(
    db: SessionDep,
    current_user: CurrentUser,
    patient_id: int,
    params: PaginationParams = Depends(),
):
    items, total = list_rappels_by_patient(db, patient_id, skip=params.skip, limit=params.limit)
    return paginated(
        [RappelResponse.model_validate(r) for r in items],
        total,
        params.skip,
        params.limit,
    )


@router.get("/{rappel_id}", response_model=RappelResponse)
def get_rappel_route(rappel_id: int, db: SessionDep, current_user: CurrentUser):
    rappel = get_rappel(db, rappel_id)
    if rappel is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rappel introuvable")
    return RappelResponse.model_validate(rappel)


@router.post("", response_model=RappelResponse, status_code=status.HTTP_201_CREATED)
def create_rappel_route(data: RappelCreate, db: SessionDep, current_user: CurrentUser):
    return RappelResponse.model_validate(create_rappel(db, data))


@router.patch("/{rappel_id}", response_model=RappelResponse)
def update_rappel_route(
    rappel_id: int,
    data: RappelUpdate,
    db: SessionDep,
    current_user: CurrentUser,
):
    rappel = get_rappel(db, rappel_id)
    if rappel is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rappel introuvable")
    return RappelResponse.model_validate(update_rappel(db, rappel, data))
