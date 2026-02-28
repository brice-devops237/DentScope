"""
Sécurité : hachage des mots de passe et tokens JWT.

- Mots de passe : bcrypt (pas de stockage en clair, conformité référentiel).
- JWT : signature HMAC-SHA256 ; payload contient sub (user_id), exp, role.
Aucune dépendance vers les modèles : on travaille sur des types simples.
"""

from datetime import UTC, datetime, timedelta
from typing import Any

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import get_settings

settings = get_settings()

# Contexte Passlib pour hachage/vérification. bcrypt recommandé (résistant aux GPU).
# Les rounds sont automatiquement gérés par passlib (sécurisé par défaut).
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain_password: str) -> str:
    """
    Retourne le hash bcrypt du mot de passe. Ne jamais stocker plain_password.
    Utilisé à la création d'utilisateur et au changement de mot de passe.
    """
    return pwd_context.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Compare le mot de passe en clair au hash stocké. Retourne True si concordance.
    Utilisé uniquement au login.
    """
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(
    subject: str | int,
    role: str,
    extra_claims: dict[str, Any] | None = None,
) -> str:
    """
    Génère un JWT d'accès. subject = identifiant utilisateur (id), role pour RBAC.
    extra_claims optionnel (ex: email) pour éviter des requêtes DB après décodage.
    """
    expire = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)
    to_encode: dict[str, Any] = {
        "sub": str(subject),
        "exp": expire,
        "type": "access",
        "role": role,
    }
    if extra_claims:
        to_encode.update(extra_claims)
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


def create_refresh_token(subject: str | int) -> str:
    """Génère un JWT de rafraîchissement (longue durée). Utilisé pour obtenir un nouvel access token."""
    expire = datetime.now(UTC) + timedelta(days=settings.refresh_token_expire_days)
    to_encode = {"sub": str(subject), "exp": expire, "type": "refresh"}
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


def decode_token(token: str) -> dict[str, Any] | None:
    """
    Décode et valide le JWT (signature + exp). Retourne le payload ou None
    si token invalide/expiré. Ne lève pas d'exception (appelant gère le cas None).
    """
    try:
        return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    except JWTError:
        return None
