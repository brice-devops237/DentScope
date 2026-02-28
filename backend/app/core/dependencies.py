"""
Dépendances FastAPI : injection de la DB et de l'utilisateur courant.

- get_db : fournit la session SQLAlchemy (déjà défini dans database, réexporté ici pour un seul point d'import).
- get_current_user : lit le JWT depuis Authorization Bearer, charge l'utilisateur en DB,
  vérifie qu'il est actif. Utilisé par les routes protégées.
- get_current_active_user : alias sémantique (même chose que get_current_user après vérification actif).
Les routes n'importent que dependencies pour éviter les imports circulaires avec models/schemas.
"""

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_token
from app.models import Utilisateur
from app.models.utilisateur import RoleEnum

# Schéma d'auth : Bearer <token>. FastAPI extrait les credentials.
security = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(security)],
    db: Annotated[Session, Depends(get_db)],
) -> Utilisateur:
    """
    Dépendance qui retourne l'utilisateur authentifié.
    Si pas de token ou token invalide/expiré : 401 Unauthorized.
    Si utilisateur désactivé (actif=False) : 403 Forbidden.
    """
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentification requise",
            headers={"WWW-Authenticate": "Bearer"},
        )
    payload = decode_token(credentials.credentials)
    if payload is None or payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalide ou expiré",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token invalide")
    try:
        uid = int(user_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token invalide")
    user = db.get(Utilisateur, uid)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalide ou expiré",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.actif:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Compte désactivé")
    return user


# Alias pour les routes qui veulent un nom explicite "utilisateur actif".
get_current_active_user = get_current_user

# Types annotés pour raccourcir les signatures de routes.
SessionDep = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[Utilisateur, Depends(get_current_user)]


def require_roles(*allowed_roles: RoleEnum):
    """
    Dépendance qui vérifie que l'utilisateur courant a l'un des rôles autorisés.
    À utiliser après get_current_user : Depends(require_roles(RoleEnum.admin, RoleEnum.praticien)).
    """

    def _check(user: Annotated[Utilisateur, Depends(get_current_user)]) -> Utilisateur:
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Droits insuffisants pour cette action",
            )
        return user

    return _check
