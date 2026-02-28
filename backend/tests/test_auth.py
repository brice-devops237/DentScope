"""Tests des routes d'authentification : login, refresh, me, bootstrap."""

import pytest
from fastapi.testclient import TestClient


def test_login_invalid_credentials(client: TestClient):
    """Login avec identifiants invalides retourne 401."""
    r = client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@test.local", "password": "wrong"},
    )
    assert r.status_code == 401
    detail = r.json().get("detail", "") or ""
    assert "incorrect" in detail.lower() or "incorrect" in str(r.json())


def test_bootstrap_creates_first_admin(client: TestClient):
    """Bootstrap crée le premier admin et retourne les tokens."""
    r = client.post(
        "/api/v1/auth/bootstrap",
        json={
            "email": "admin@test.local",
            "password": "TestPass1",
            "nom": "Admin",
            "prenom": "Test",
        },
    )
    assert r.status_code == 201
    data = r.json()
    assert "access_token" in data
    assert "refresh_token" in data


def test_login_success(client: TestClient, auth_headers: dict):
    """Login avec identifiants valides (utilisateur créé par fixture) retourne 200."""
    r = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@test.local", "password": "TestPass1"},
    )
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_me_requires_auth(client: TestClient):
    """GET /auth/me sans token retourne 401."""
    r = client.get("/api/v1/auth/me")
    assert r.status_code == 401


def test_me_with_token(client: TestClient, auth_headers: dict):
    """GET /auth/me avec token valide retourne le profil."""
    r = client.get("/api/v1/auth/me", headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["email"] == "admin@test.local"
    assert data["nom"] == "Admin"
    assert "id" in data


def test_refresh_invalid_token(client: TestClient):
    """POST /auth/refresh avec token invalide retourne 401."""
    r = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": "invalid-token"},
    )
    assert r.status_code == 401


def test_refresh_success(client: TestClient, auth_headers: dict):
    """Obtenir un refresh token via login puis échanger contre un nouvel access token."""
    r = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@test.local", "password": "TestPass1"},
    )
    assert r.status_code == 200
    refresh = r.json()["refresh_token"]
    r2 = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    assert r2.status_code == 200
    assert "access_token" in r2.json()
