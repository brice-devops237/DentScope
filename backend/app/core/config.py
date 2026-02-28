"""
Configuration centralisée de l'application.

Charge les variables d'environnement et expose des paramètres typés.
Aucune logique métier : uniquement lecture et validation des settings.
En production, SECRET_KEY doit être définie et suffisamment forte (validation au chargement).
"""

from functools import lru_cache
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Objet de configuration unique (singleton via get_settings).
    Toutes les clés sont optionnelles et ont une valeur par défaut adaptée au dev.
    En production, SECRET_KEY est obligatoire et doit comporter au moins 32 caractères.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ─── Application ─────────────────────────────────────────────────────────
    app_name: str = Field(default="DentScope API", description="Nom exposé dans l'API")
    debug: bool = Field(default=False, description="Mode debug (tracebacks détaillés)")
    environment: Literal["development", "staging", "production"] = Field(
        default="development", description="Environnement d'exécution"
    )

    # ─── Base de données ─────────────────────────────────────────────────────
    database_url: str = Field(
        default="sqlite:///./dentscope.db",
        description="URL SQLAlchemy : sqlite:///./dentscope.db (local) ou postgresql+psycopg2://... (production)",
    )

    # ─── Sécurité JWT ────────────────────────────────────────────────────────
    secret_key: str = Field(
        default="change-me-in-production-use-openssl-rand-hex-32",
        description="Clé secrète pour signature des tokens JWT (min. 32 caractères en production)",
    )
    algorithm: str = Field(default="HS256", description="Algorithme JWT")
    access_token_expire_minutes: int = Field(
        default=60,
        description="Durée de validité du token d'accès en minutes",
    )
    refresh_token_expire_days: int = Field(default=7, description="Durée du refresh token en jours")

    # ─── Politique mots de passe ─────────────────────────────────────────────
    password_min_length: int = Field(default=8, description="Longueur minimale du mot de passe")
    password_require_uppercase: bool = Field(default=True, description="Exiger une majuscule")
    password_require_digit: bool = Field(default=True, description="Exiger un chiffre")
    max_login_attempts: int = Field(
        default=5,
        description="Nombre d'échecs avant verrouillage du compte",
    )
    lockout_minutes: int = Field(default=15, description="Durée du verrouillage en minutes")

    # ─── CORS ────────────────────────────────────────────────────────────────
    cors_origins: list[str] = Field(
        default=["http://localhost:5173", "http://127.0.0.1:5173"],
        description="Origines autorisées pour CORS (frontend). Ne pas utiliser '*' avec allow_credentials.",
    )

    # ─── Bootstrap (premier admin) ────────────────────────────────────────────
    bootstrap_enabled: bool = Field(
        default=True,
        description="Autoriser POST /auth/bootstrap. Désactiver en production après premier déploiement.",
    )

    @model_validator(mode="after")
    def validate_secret_key_in_production(self):
        """En production, exiger une clé secrète d'au moins 32 caractères et différente du défaut."""
        if self.environment != "production":
            return self
        default = "change-me-in-production-use-openssl-rand-hex-32"
        if self.secret_key == default or len(self.secret_key) < 32:
            raise ValueError(
                "En production, SECRET_KEY doit être définie dans l'environnement "
                "et comporter au moins 32 caractères (ex: openssl rand -hex 32)."
            )
        return self


@lru_cache
def get_settings() -> Settings:
    """
    Retourne l'instance unique des settings (cache au premier appel).
    Évite de recharger le fichier .env à chaque requête.
    """
    return Settings()
