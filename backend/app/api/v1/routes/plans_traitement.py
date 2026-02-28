"""Routes Plans de traitement (M7)."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.dependencies import CurrentUser, SessionDep
from app.schemas.common import PaginationParams, paginated
from app.schemas.plan_traitement import (
    PlanTraitementCreate,
    PlanTraitementResponse,
    PlanTraitementUpdate,
)
from app.services.plan_traitement_service import (
    create_plan_traitement,
    get_plan_traitement,
    list_plans_by_patient,
    update_plan_traitement,
)

router = APIRouter(prefix="/plans-traitement", tags=["plans-traitement"])


@router.get("", response_model=dict)
def list_plans(
    db: SessionDep,
    current_user: CurrentUser,
    patient_id: int,
    params: PaginationParams = Depends(),
):
    items, total = list_plans_by_patient(db, patient_id, skip=params.skip, limit=params.limit)
    return paginated(
        [PlanTraitementResponse.model_validate(p) for p in items],
        total,
        params.skip,
        params.limit,
    )


@router.get("/{plan_id}", response_model=PlanTraitementResponse)
def get_plan(plan_id: int, db: SessionDep, current_user: CurrentUser):
    plan = get_plan_traitement(db, plan_id)
    if plan is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan de traitement introuvable")
    return PlanTraitementResponse.model_validate(plan)


@router.post("", response_model=PlanTraitementResponse, status_code=status.HTTP_201_CREATED)
def create_plan(data: PlanTraitementCreate, db: SessionDep, current_user: CurrentUser):
    return PlanTraitementResponse.model_validate(create_plan_traitement(db, data))


@router.patch("/{plan_id}", response_model=PlanTraitementResponse)
def update_plan(
    plan_id: int,
    data: PlanTraitementUpdate,
    db: SessionDep,
    current_user: CurrentUser,
):
    plan = get_plan_traitement(db, plan_id)
    if plan is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan de traitement introuvable")
    return PlanTraitementResponse.model_validate(update_plan_traitement(db, plan, data))
