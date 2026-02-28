"""
Point d'entrée FastAPI DentScope.

- CORS configuré depuis les settings.
- Headers de sécurité HTTP (X-Content-Type-Options, X-Frame-Options, etc.).
- Rate limiting sur les routes sensibles (login, bootstrap) via slowapi.
- Création des tables au démarrage (create_all) pour le dev ; en production préférer Alembic.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.api.v1 import api_router
from app.core.config import get_settings
from app.core.database import Base, engine
from app.core.rate_limit import limiter

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Au démarrage : création des tables si nécessaire. Au shutdown : rien à libérer."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.app_name,
    description="API de gestion de cabinet dentaire (DentScope) – Patients, RDV, Actes, Devis, Paiements.",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Rate limiting : stockage en mémoire par IP. Limiter attaché à l'app pour les routes décorées.
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Headers de sécurité : réduisent les risques XSS, clickjacking, MIME sniffing.
# À placer avant CORS pour que toutes les réponses les incluent.
class SecurityHeadersMiddleware:
    """Ajoute les en-têtes de sécurité recommandés (OWASP) à chaque réponse."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def send_with_headers(message):
            if message["type"] == "http.response.start":
                headers = list(message.get("headers", []))
                headers.append((b"x-content-type-options", b"nosniff"))
                headers.append((b"x-frame-options", b"DENY"))
                headers.append((b"x-xss-protection", b"1; mode=block"))
                headers.append((b"referrer-policy", b"strict-origin-when-cross-origin"))
                message["headers"] = headers
            await send(message)

        await self.app(scope, receive, send_with_headers)

app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")


@app.get("/")
def root():
    """Point de santé et entrée de l'API (redirection vers /docs en dev)."""
    return {"app": settings.app_name, "docs": "/docs", "api": "/api/v1"}
