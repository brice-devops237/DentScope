"""Routes Admin : audit log, export dossier patient (M20, RGPD)."""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.core.dependencies import CurrentUser, SessionDep, require_roles
from app.core.rate_limit import limiter
from app.models.utilisateur import RoleEnum
from app.schemas.common import PaginationParams, paginated
from app.services.audit_read_service import list_audit_logs
from app.services.export_patient_service import export_patient_dossier

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/audit-logs", response_model=dict)
@limiter.limit("30/minute")
def list_audit_logs_route(
    request: Request,
    db: SessionDep,
    current_user: Annotated[CurrentUser, Depends(require_roles(RoleEnum.admin))],
    params: PaginationParams = Depends(),
    table: str | None = None,
    utilisateur_id: int | None = None,
    since: datetime | None = None,
):
    """Liste des entrées d'audit (réservé admin). Filtres optionnels : table, utilisateur_id, since."""
    items, total = list_audit_logs(
        db,
        table_concernée=table,
        utilisateur_id=utilisateur_id,
        since=since,
        skip=params.skip,
        limit=params.limit,
    )
    return paginated(
        [
            {
                "id": e.id,
                "utilisateur_id": e.utilisateur_id,
                "action": e.action,
                "table_concernée": e.table_concernée,
                "enregistrement_id": e.enregistrement_id,
                "date_action": e.date_action.isoformat() if e.date_action else None,
            }
            for e in items
        ],
        total,
        params.skip,
        params.limit,
    )


@router.get("/patients/{patient_id}/export")
@limiter.limit("10/minute")
def export_patient_route(
    request: Request,
    patient_id: int,
    db: SessionDep,
    current_user: Annotated[CurrentUser, Depends(require_roles(RoleEnum.admin, RoleEnum.praticien))],
):
    """Export du dossier patient (RGPD, transfert confrère). Limité à 10 req/min par IP. Retourne un JSON structuré."""
    data = export_patient_dossier(db, patient_id)
    if data is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient introuvable")
    return data
