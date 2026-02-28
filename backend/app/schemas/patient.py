"""
Schémas Patient : CRUD et réponses pour le dossier patient.

Create : champs obligatoires minimaux (nom, prénom) + optionnels.
Update : tous les champs optionnels (PATCH partiel).
Read : tous les champs exposés (sans created_by détaillé si besoin masqué).
"""

import re
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


# Code postal français : 5 chiffres (métropole) ou 2 chiffres + 3 chiffres (DOM-TOM, ex. 97100).
CODE_POSTAL_RE = re.compile(r"^\d{2}\s?\d{3}$|^\d{5}$")


class PatientBase(BaseModel):
    """Champs communs entre create et update."""
    nom: str = Field(..., min_length=1, max_length=100)
    prenom: str = Field(..., min_length=1, max_length=100)
    civilite: str | None = Field(None, max_length=10)
    date_naissance: date | None = None
    sexe: str | None = Field(None, max_length=1)
    lieu_naissance: str | None = Field(None, max_length=100)
    nationalite: str | None = Field(None, max_length=50)
    adresse: str | None = None
    code_postal: str | None = Field(None, max_length=10)
    ville: str | None = Field(None, max_length=100)
    telephone: str | None = Field(None, max_length=20)
    email: str | None = Field(None, max_length=255)
    nss: str | None = Field(None, max_length=15)
    mutuelle: str | None = Field(None, max_length=100)
    numero_adherent: str | None = Field(None, max_length=50)
    medecin_traitant: str | None = Field(None, max_length=200)
    allergies: str | None = None
    antecedents: str | None = None
    consentements: str | None = None
    titulaire_id: int | None = None
    memo: str | None = None

    @field_validator("code_postal")
    @classmethod
    def code_postal_france(cls, v: str | None) -> str | None:
        """Si renseigné, doit être un code postal français valide (5 chiffres ou 2+3)."""
        if v is None or (isinstance(v, str) and v.strip() == ""):
            return None
        s = v.strip()
        if not CODE_POSTAL_RE.match(s):
            raise ValueError("Code postal invalide (attendu : 5 chiffres, ex. 75001 ou 97100)")
        return s

    @field_validator("email")
    @classmethod
    def email_format(cls, v: str | None) -> str | None:
        """Si renseigné, doit être une adresse email valide."""
        if v is None or (isinstance(v, str) and v.strip() == ""):
            return None
        s = v.strip()
        if "@" not in s or "." not in s.split("@")[-1] or len(s.split("@")) != 2:
            raise ValueError("Adresse email invalide")
        return s


class PatientCreate(PatientBase):
    """Création d'un patient (date_creation peut être renseignée ou laissée au service)."""
    date_creation: date | None = None


class PatientUpdate(BaseModel):
    """Mise à jour partielle : tous les champs optionnels. Mêmes validations que PatientBase pour code_postal et email."""
    nom: str | None = Field(None, min_length=1, max_length=100)
    prenom: str | None = Field(None, min_length=1, max_length=100)
    civilite: str | None = None
    date_naissance: date | None = None
    sexe: str | None = None
    lieu_naissance: str | None = None
    nationalite: str | None = None
    adresse: str | None = None
    code_postal: str | None = None
    ville: str | None = None
    telephone: str | None = None
    email: str | None = None
    nss: str | None = None
    mutuelle: str | None = None
    numero_adherent: str | None = None
    date_derniere_visite: date | None = None
    medecin_traitant: str | None = None
    allergies: str | None = None
    antecedents: str | None = None
    consentements: str | None = None
    actif: bool | None = None
    titulaire_id: int | None = None
    memo: str | None = None

    @field_validator("code_postal")
    @classmethod
    def code_postal_france(cls, v: str | None) -> str | None:
        if v is None or (isinstance(v, str) and v.strip() == ""):
            return None
        s = v.strip()
        if not CODE_POSTAL_RE.match(s):
            raise ValueError("Code postal invalide (attendu : 5 chiffres, ex. 75001 ou 97100)")
        return s

    @field_validator("email")
    @classmethod
    def email_format(cls, v: str | None) -> str | None:
        if v is None or (isinstance(v, str) and v.strip() == ""):
            return None
        s = v.strip()
        if "@" not in s or "." not in s.split("@")[-1] or len(s.split("@")) != 2:
            raise ValueError("Adresse email invalide")
        return s


class PatientResponse(PatientBase):
    """Patient tel que retourné par l'API (avec id et dates de traçabilité)."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    date_creation: date | None = None
    date_derniere_visite: date | None = None
    created_by: int | None = None
    actif: bool = True
    titulaire_id: int | None = None
    memo: str | None = None
    created_at: datetime
    updated_at: datetime
