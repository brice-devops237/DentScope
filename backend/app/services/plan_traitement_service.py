"""Service Plan de traitement (M7)."""

from typing import Sequence

from sqlalchemy.orm import Session

from app.models.plan_traitement import PlanTraitement
from app.schemas.plan_traitement import PlanTraitementCreate, PlanTraitementUpdate


def create_plan_traitement(db: Session, data: PlanTraitementCreate) -> PlanTraitement:
    plan = PlanTraitement(
        patient_id=data.patient_id,
        statut=data.statut,
        contenu_sequences=data.contenu_sequences,
        motif_abandon=data.motif_abandon,
    )
    db.add(plan)
    db.flush()
    return plan


def get_plan_traitement(db: Session, plan_id: int) -> PlanTraitement | None:
    return db.get(PlanTraitement, plan_id)


def list_plans_by_patient(
    db: Session,
    patient_id: int,
    skip: int = 0,
    limit: int = 50,
) -> tuple[Sequence[PlanTraitement], int]:
    q = db.query(PlanTraitement).filter(PlanTraitement.patient_id == patient_id)
    total = q.count()
    items = q.order_by(PlanTraitement.id.desc()).offset(skip).limit(limit).all()
    return items, total


def update_plan_traitement(
    db: Session, plan: PlanTraitement, data: PlanTraitementUpdate
) -> PlanTraitement:
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if hasattr(plan, key):
            setattr(plan, key, value)
    db.add(plan)
    db.flush()
    return plan
