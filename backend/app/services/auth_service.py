"""
Service d'authentification : login, refresh, création d'utilisateur.

- Login : vérification email/mot de passe, mise à jour derniere_connexion, retour des tokens.
- Refresh : décodage du refresh token, génération d'un nouvel access token.
- Création utilisateur : réservée à l'admin ; hachage du mot de passe, pas de mot de passe en réponse.
"""

import re
from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models import Utilisateur
from app.models.utilisateur import RoleEnum
from app.schemas.auth import UserCreate

settings = get_settings()


def validate_password_complexity(password: str) -> None:
    """Lève ValueError si le mot de passe ne respecte pas la politique."""
    if len(password) < settings.password_min_length:
        raise ValueError(f"Le mot de passe doit contenir au moins {settings.password_min_length} caractères")
    if settings.password_require_uppercase and not re.search(r"[A-Z]", password):
        raise ValueError("Le mot de passe doit contenir au moins une majuscule")
    if settings.password_require_digit and not re.search(r"\d", password):
        raise ValueError("Le mot de passe doit contenir au moins un chiffre")


def get_user_by_email(db: Session, email: str) -> Utilisateur | None:
    """Retourne l'utilisateur dont l'email est donné, ou None."""
    return db.query(Utilisateur).filter(Utilisateur.email == email.strip().lower()).first()


def _is_locked(user: Utilisateur) -> bool:
    """True si le compte est verrouillé (locked_until dans le futur)."""
    if not getattr(user, "locked_until", None):
        return False
    return user.locked_until > datetime.now(UTC)


def _reset_lock(db: Session, user: Utilisateur) -> None:
    """Réinitialise les tentatives et le verrou après un login réussi."""
    user.failed_login_attempts = 0
    user.locked_until = None
    db.add(user)
    db.flush()


def _record_failed_login(db: Session, user: Utilisateur) -> None:
    """Incrémente les échecs et verrouille si >= max_login_attempts."""
    user.failed_login_attempts = (getattr(user, "failed_login_attempts", 0) or 0) + 1
    if user.failed_login_attempts >= settings.max_login_attempts:
        user.locked_until = datetime.now(UTC) + timedelta(minutes=settings.lockout_minutes)
    db.add(user)
    db.flush()


def authenticate_user(
    db: Session, email: str, password: str
) -> tuple[Utilisateur | None, str | None]:
    """
    Retourne (user, None) si OK, (None, "locked") si compte verrouillé, (None, "invalid") sinon.
    En cas d'échec, incrémente failed_login_attempts et verrouille après max_login_attempts.
    """
    user = get_user_by_email(db, email)
    if user is None:
        return None, "invalid"
    if not user.actif:
        return None, "invalid"
    if _is_locked(user):
        return None, "locked"
    if not verify_password(password, user.mot_de_passe_hash):
        _record_failed_login(db, user)
        return None, "invalid"
    _reset_lock(db, user)
    return user, None


def update_last_login(db: Session, user: Utilisateur) -> None:
    """Met à jour derniere_connexion à maintenant (appelé après login réussi)."""
    user.derniere_connexion = datetime.now(UTC)
    db.add(user)
    db.flush()


def create_user(db: Session, data: UserCreate) -> Utilisateur:
    """Crée un utilisateur (mot de passe haché). Valide la complexité du mot de passe avant création."""
    validate_password_complexity(data.password)
    user = Utilisateur(
        email=data.email.strip().lower(),
        nom=data.nom.strip(),
        prenom=data.prenom.strip(),
        mot_de_passe_hash=hash_password(data.password),
        role=data.role,
        actif=True,
    )
    db.add(user)
    db.flush()
    return user


def bootstrap_first_admin(
    db: Session, email: str, password: str, nom: str, prenom: str
) -> Utilisateur | None:
    """
    Crée le premier utilisateur (admin) si aucun utilisateur n'existe.
    Retourne l'utilisateur créé ou None si au moins un utilisateur existe déjà.
    """
    if db.query(Utilisateur).count() > 0:
        return None
    validate_password_complexity(password)
    user = Utilisateur(
        email=email.strip().lower(),
        nom=nom.strip(),
        prenom=prenom.strip(),
        mot_de_passe_hash=hash_password(password),
        role=RoleEnum.admin,
        actif=True,
    )
    db.add(user)
    db.flush()
    return user


def get_access_token_payload_for_user(user: Utilisateur) -> dict:
    """Construit le payload pour create_access_token (sub, role, extra)."""
    return create_access_token(
        subject=user.id,
        role=user.role.value,
        extra_claims={"email": user.email},
    )


def login_flow(db: Session, email: str, password: str) -> tuple[Utilisateur, str, str] | tuple[None, str]:
    """
    Authentification complète. Retourne (user, access_token, refresh_token) ou (None, "locked") / (None, "invalid").
    """
    user, failure = authenticate_user(db, email, password)
    if user is None:
        return None, failure
    update_last_login(db, user)
    access = get_access_token_payload_for_user(user)
    refresh = create_refresh_token(user.id)
    return user, access, refresh


def refresh_flow(db: Session, refresh_token: str) -> tuple[Utilisateur, str] | None:
    """
    Valide le refresh token et retourne (user, nouvel access_token) ou None.
    Ne génère pas de nouveau refresh token (rotation optionnelle à ajouter).
    """
    payload = decode_token(refresh_token)
    if payload is None or payload.get("type") != "refresh":
        return None
    sub = payload.get("sub")
    if not sub:
        return None
    try:
        uid = int(sub)
    except ValueError:
        return None
    user = db.get(Utilisateur, uid)
    if user is None or not user.actif:
        return None
    access = get_access_token_payload_for_user(user)
    return user, access
