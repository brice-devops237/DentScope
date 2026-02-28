"""
Routes d'authentification : login, refresh, création d'utilisateur (admin).

POST /auth/login : email + password -> access_token, refresh_token (rate limit 5/min par IP).
POST /auth/refresh : refresh_token -> nouvel access_token.
POST /auth/register : (admin) création d'un utilisateur (UserCreate).
GET /auth/me : utilisateur courant (Bearer token).
POST /auth/bootstrap : premier admin si base vide (rate limit 3/min, désactivable en prod).
"""

from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.core.dependencies import CurrentUser, SessionDep, get_current_user
from app.core.config import get_settings
from app.core.rate_limit import limiter
from app.models import Utilisateur
from app.models.utilisateur import RoleEnum
from app.schemas.auth import (
    BootstrapRequest,
    LoginRequest,
    RefreshRequest,
    TokenPair,
    UserCreate,
    UserResponse,
)
from app.services.auth_service import (
    bootstrap_first_admin,
    create_user,
    get_user_by_email,
    get_access_token_payload_for_user,
    login_flow,
    refresh_flow,
    update_last_login,
)
from app.core.security import create_refresh_token

router = APIRouter(prefix="/auth", tags=["auth"])
settings = get_settings()


@router.post("/login", response_model=TokenPair)
@limiter.limit("5/minute")
def login(request: Request, credentials: LoginRequest, db: SessionDep):
    """
    Authentification : vérifie email/mot de passe, retourne les deux tokens.
    Retourne 423 si compte verrouillé après trop d'échecs. Limité à 5 req/min par IP.
    """
    result = login_flow(db, credentials.email, credentials.password)
    if result[0] is None:
        reason = result[1]
        if reason == "locked":
            raise HTTPException(
                status_code=status.HTTP_423_LOCKED,
                detail="Compte temporairement verrouillé. Réessayez plus tard.",
            )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect",
        )
    user, access_token, refresh_token = result
    return TokenPair(
        access_token=access_token,
        refresh_token=refresh_token,
    )


@router.post("/refresh", response_model=TokenPair)
@limiter.limit("10/minute")
def refresh(request: Request, body: RefreshRequest, db: SessionDep):
    """
    Échange un refresh_token valide contre un nouvel access_token. Limité à 10 req/min par IP.
    """
    if not body.refresh_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="refresh_token requis",
        )
    result = refresh_flow(db, body.refresh_token)
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token invalide ou expiré",
        )
    user, access_token = result
    return TokenPair(
        access_token=access_token,
        refresh_token=body.refresh_token,
    )


@router.post("/register", response_model=UserResponse)
def register(data: UserCreate, db: SessionDep, current_user: CurrentUser):
    """
    Création d'un utilisateur (réservé aux admins). Mot de passe haché côté service.
    Complexité du mot de passe validée (longueur, majuscule, chiffre).
    """
    if current_user.role != RoleEnum.admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Droits administrateur requis")
    if get_user_by_email(db, data.email):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cet email est déjà utilisé")
    try:
        user = create_user(db, data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return UserResponse(
        id=user.id,
        email=user.email,
        nom=user.nom,
        prenom=user.prenom,
        role=user.role,
        actif=user.actif,
    )


@router.get("/me", response_model=UserResponse)
def me(current_user: CurrentUser):
    """Retourne le profil de l'utilisateur authentifié."""
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        nom=current_user.nom,
        prenom=current_user.prenom,
        role=current_user.role,
        actif=current_user.actif,
    )


@router.post("/bootstrap", response_model=TokenPair, status_code=status.HTTP_201_CREATED)
@limiter.limit("3/minute")
def bootstrap(request: Request, data: BootstrapRequest, db: SessionDep):
    """
    Crée le premier utilisateur (admin) si la base est vide. Retourne les tokens.
    Désactivé si BOOTSTRAP_ENABLED=false ou si ENVIRONMENT=production (après premier déploiement).
    Limité à 3 req/min par IP.
    """
    if not settings.bootstrap_enabled:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bootstrap désactivé. Utilisez /auth/login ou /auth/register.",
        )
    if settings.environment == "production":
        # En production, n'autoriser que si aucun utilisateur n'existe (premier déploiement).
        if db.query(Utilisateur).count() > 0:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Bootstrap non autorisé en production lorsque des utilisateurs existent.",
            )
    user = bootstrap_first_admin(
        db, data.email, data.password, data.nom, data.prenom
    )
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Des utilisateurs existent déjà. Utilisez /auth/login ou /auth/register.",
        )
    update_last_login(db, user)
    access = get_access_token_payload_for_user(user)
    refresh_token = create_refresh_token(user.id)
    return TokenPair(access_token=access, refresh_token=refresh_token)
