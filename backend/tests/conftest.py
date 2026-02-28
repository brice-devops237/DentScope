"""
Configuration pytest pour DentScope backend.

- Base SQLite en mémoire pour isoler les tests.
- SECRET_KEY définie pour éviter la validation production.
- Client HTTP via TestClient (Starlette).
"""

import os
import sys

# Définir l'environnement de test avant tout import de app
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "x" * 32)
os.environ.setdefault("BOOTSTRAP_ENABLED", "true")

# S'assurer que le backend est sur le path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient

from app.core.database import Base, get_db, engine, session_factory
from main import app


def override_get_db() -> Generator:
    """Session de test : même engine (SQLite mémoire), rollback en fin de requête."""
    session = session_factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


@pytest.fixture(scope="session")
def _create_tables():
    """Crée les tables une fois pour toute la session de tests."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(_create_tables):
    """Client HTTP avec dépendance DB overridée."""
    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app, base_url="http://test") as c:
            yield c
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def auth_headers(client):
    """
    Crée un premier utilisateur via bootstrap, effectue un login, retourne les headers Authorization.
    À utiliser pour les tests des routes protégées.
    """
    r = client.post(
        "/api/v1/auth/bootstrap",
        json={
            "email": "admin@test.local",
            "password": "TestPass1",
            "nom": "Admin",
            "prenom": "Test",
        },
    )
    assert r.status_code == 201, r.json()
    access = r.json()["access_token"]
    return {"Authorization": f"Bearer {access}"}
