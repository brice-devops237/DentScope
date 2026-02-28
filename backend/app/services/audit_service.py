"""
Service d'audit : enregistrement des actions sensibles dans AuditLog.

Utilisé par les autres services pour tracer les modifications (patient, actes, etc.).
Un seul point d'écriture pour l'audit ; pas de logique métier ici.
"""

from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


def log_action(
    db: Session,
    *,
    utilisateur_id: int | None,
    action: str,
    table_concernée: str,
    enregistrement_id: int | None = None,
    ancienne_valeur: str | None = None,
    nouvelle_valeur: str | None = None,
) -> AuditLog:
    """
    Crée une entrée d'audit et la persiste. Retourne l'entrée créée.
    Les valeurs ancienne/nouvelle sont optionnelles (sérialisées en string par l'appelant si besoin).
    """
    entry = AuditLog(
        utilisateur_id=utilisateur_id,
        action=action,
        table_concernée=table_concernée,
        enregistrement_id=enregistrement_id,
        ancienne_valeur=ancienne_valeur,
        nouvelle_valeur=nouvelle_valeur,
    )
    db.add(entry)
    db.flush()
    return entry
