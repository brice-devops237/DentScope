"""Package API v1 : agrégation des routeurs."""

from fastapi import APIRouter

from app.api.v1.routes import (
    actes,
    admin,
    auth,
    cabinets,
    devis,
    documents,
    indicateurs,
    paiements,
    patients,
    plans_traitement,
    praticiens,
    protocoles,
    rappels,
    rendez_vous,
)

api_router = APIRouter(prefix="/v1")

api_router.include_router(auth.router)
api_router.include_router(patients.router)
api_router.include_router(rendez_vous.router)
api_router.include_router(actes.router)
api_router.include_router(devis.router)
api_router.include_router(paiements.router)
api_router.include_router(cabinets.router)
api_router.include_router(praticiens.router)
api_router.include_router(plans_traitement.router)
api_router.include_router(documents.router)
api_router.include_router(rappels.router)
api_router.include_router(protocoles.router)
api_router.include_router(indicateurs.router)
api_router.include_router(admin.router)
