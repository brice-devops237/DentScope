"""
Schémas d'authentification : login, tokens, création utilisateur.

Request : LoginRequest (email, password). Response : TokenPair (access, refresh).
Création utilisateur (admin) : UserCreate avec mot de passe en clair (haché côté service).
"""

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.utilisateur import RoleEnum


class LoginRequest(BaseModel):
    """Corps de la requête POST /auth/login."""
    email: EmailStr
    password: str = Field(..., min_length=1)


class TokenPair(BaseModel):
    """Réponse login / refresh : paire de tokens JWT."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    """Corps de la requête POST /auth/refresh (optionnel si token en header)."""
    refresh_token: str | None = None


class BootstrapRequest(BaseModel):
    """Création du premier admin (aucun utilisateur en base)."""
    email: EmailStr
    password: str = Field(..., min_length=8)
    nom: str = Field(..., min_length=1, max_length=100)
    prenom: str = Field(..., min_length=1, max_length=100)


class UserCreate(BaseModel):
    """Création d'un utilisateur par un admin (mot de passe en clair, haché côté service)."""
    email: EmailStr
    password: str = Field(..., min_length=8)
    nom: str = Field(..., min_length=1, max_length=100)
    prenom: str = Field(..., min_length=1, max_length=100)
    role: RoleEnum = RoleEnum.secretaire


class UserResponse(BaseModel):
    """Utilisateur retourné par l'API (sans mot de passe)."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    nom: str
    prenom: str
    role: RoleEnum
    actif: bool
