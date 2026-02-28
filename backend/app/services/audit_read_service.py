"""Service AuditLog : lecture (M20, réservé admin)."""

from datetime import datetime
from typing import Sequence

from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog

# Liste blanche des noms de tables autorisés pour le filtre table_concernée.
# Évite l'injection ou l'énumération de tables via paramètre de requête.
ALLOWED_AUDIT_TABLES = frozenset({
    "patients",
    "devis",
    "paiements",
    "rendez_vous",
    "actes",
    "utilisateurs",
    "audit_logs",
})


def list_audit_logs(
    db: Session,
    table_concernée: str | None = None,
    utilisateur_id: int | None = None,
    since: datetime | None = None,
    skip: int = 0,
    limit: int = 100,
) -> tuple[Sequence[AuditLog], int]:
    """
    Liste paginée des entrées d'audit avec filtres optionnels.
    table_concernée n'est appliqué que s'il figure dans ALLOWED_AUDIT_TABLES.
    """
    q = db.query(AuditLog)
    if table_concernée and table_concernée.strip() in ALLOWED_AUDIT_TABLES:
        q = q.filter(AuditLog.table_concernée == table_concernée.strip())
    if utilisateur_id is not None:
        q = q.filter(AuditLog.utilisateur_id == utilisateur_id)
    if since is not None:
        q = q.filter(AuditLog.date_action >= since)
    total = q.count()
    items = q.order_by(AuditLog.date_action.desc()).offset(skip).limit(limit).all()
    return items, total
