"""Tests des routes patients : liste, détail, création, mise à jour."""

import pytest
from fastapi.testclient import TestClient


def test_list_patients_requires_auth(client: TestClient):
    """GET /patients sans token retourne 401."""
    r = client.get("/api/v1/patients")
    assert r.status_code == 401


def test_list_patients_empty(client: TestClient, auth_headers: dict):
    """GET /patients avec auth retourne une liste (vide au départ)."""
    r = client.get("/api/v1/patients", headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert "items" in data
    assert "total" in data
    assert data["total"] == 0
    assert data["items"] == []


def test_create_patient(client: TestClient, auth_headers: dict):
    """POST /patients crée un patient et retourne 201."""
    r = client.post(
        "/api/v1/patients",
        headers=auth_headers,
        json={
            "nom": "Dupont",
            "prenom": "Jean",
            "email": "jean.dupont@test.local",
        },
    )
    assert r.status_code == 201
    data = r.json()
    assert data["nom"] == "Dupont"
    assert data["prenom"] == "Jean"
    assert data["id"] is not None


def test_get_patient_not_found(client: TestClient, auth_headers: dict):
    """GET /patients/999999 retourne 404."""
    r = client.get("/api/v1/patients/999999", headers=auth_headers)
    assert r.status_code == 404


def test_get_patient_success(client: TestClient, auth_headers: dict):
    """Après création, GET /patients/{id} retourne le patient."""
    create = client.post(
        "/api/v1/patients",
        headers=auth_headers,
        json={"nom": "Martin", "prenom": "Marie"},
    )
    assert create.status_code == 201
    pid = create.json()["id"]
    r = client.get(f"/api/v1/patients/{pid}", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["nom"] == "Martin"


def test_update_patient(client: TestClient, auth_headers: dict):
    """PATCH /patients/{id} met à jour le patient."""
    create = client.post(
        "/api/v1/patients",
        headers=auth_headers,
        json={"nom": "Bernard", "prenom": "Paul"},
    )
    assert create.status_code == 201
    pid = create.json()["id"]
    r = client.patch(
        f"/api/v1/patients/{pid}",
        headers=auth_headers,
        json={"telephone": "0600000000"},
    )
    assert r.status_code == 200
    assert r.json().get("telephone") == "0600000000"
