"""Routes Protocoles (M16)."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.dependencies import CurrentUser, SessionDep
from app.schemas.common import PaginationParams, paginated
from app.schemas.protocole import ProtocoleCreate, ProtocoleResponse, ProtocoleUpdate
from app.services.protocole_service import (
    create_protocole,
    get_protocole,
    list_protocoles,
    update_protocole,
)

router = APIRouter(prefix="/protocoles", tags=["protocoles"])


@router.get("", response_model=dict)
def list_protocoles_route(
    db: SessionDep,
    current_user: CurrentUser,
    params: PaginationParams = Depends(),
    categorie: str | None = None,
):
    items, total = list_protocoles(db, categorie=categorie, skip=params.skip, limit=params.limit)
    return paginated(
        [ProtocoleResponse.model_validate(p) for p in items],
        total,
        params.skip,
        params.limit,
    )


@router.get("/{protocole_id}", response_model=ProtocoleResponse)
def get_protocole_route(protocole_id: int, db: SessionDep, current_user: CurrentUser):
    protocole = get_protocole(db, protocole_id)
    if protocole is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Protocole introuvable")
    return ProtocoleResponse.model_validate(protocole)


@router.post("", response_model=ProtocoleResponse, status_code=status.HTTP_201_CREATED)
def create_protocole_route(data: ProtocoleCreate, db: SessionDep, current_user: CurrentUser):
    return ProtocoleResponse.model_validate(create_protocole(db, data))


@router.patch("/{protocole_id}", response_model=ProtocoleResponse)
def update_protocole_route(
    protocole_id: int,
    data: ProtocoleUpdate,
    db: SessionDep,
    current_user: CurrentUser,
):
    protocole = get_protocole(db, protocole_id)
    if protocole is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Protocole introuvable")
    return ProtocoleResponse.model_validate(update_protocole(db, protocole, data))
