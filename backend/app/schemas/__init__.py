"""Schémas Pydantic pour la validation des entrées/sorties API."""

from app.schemas.acte import ActeCreate, ActeResponse, ActeUpdate
from app.schemas.auth import LoginRequest, TokenPair, UserCreate, UserResponse
from app.schemas.common import MessageResponse, PaginationParams, PaginatedResponse, paginated
from app.schemas.devis import DevisCreate, DevisResponse, DevisUpdate, LigneDevisCreate, LigneDevisResponse
from app.schemas.patient import PatientCreate, PatientResponse, PatientUpdate
from app.schemas.paiement import PaiementCreate, PaiementResponse, TraitementRealiseCreate, TraitementRealiseResponse
from app.schemas.rendez_vous import (
    RendezVousAnnulation,
    RendezVousCreate,
    RendezVousResponse,
    RendezVousUpdate,
)
