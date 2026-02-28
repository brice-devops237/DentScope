# DentScope Backend

API REST FastAPI pour la gestion de cabinet dentaire, alignée sur les spécifications (MODELES-DONNEES.md, DOCUMENT-SYSTEME-COMPLET.md).

## Structure et flux

```
Requête HTTP
    → main.py (FastAPI app, CORS, lifespan)
    → api/v1/ (routeur /api/v1)
        → routes/* (auth, patients, rendez_vous, actes, devis, paiements)
            → dependencies (get_db, get_current_user)
            → schemas (validation entrée/sortie)
            → services/* (logique métier, règles)
                → models (SQLAlchemy), audit_service
    → Réponse JSON
```

- **Aucune boucle circulaire** : les modèles n’importent que `Base` et mixins ; les relations utilisent des noms en chaîne (`"Patient"`, `"Praticien"`). Les services n’importent pas les routes ; les routes appellent les services et les schémas.
- **Traçabilité** : `audit_service.log_action` est utilisé dans `patient_service.update_patient` ; à étendre selon besoin (devis, actes sensibles).
- **Sécurité** : mot de passe haché (bcrypt), JWT (access + refresh), rôle dans le token ; `get_current_user` vérifie le Bearer et charge l’utilisateur actif.

## Démarrage

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
# Créer un environnement virtuel et lancer l’API (base locale SQLite par défaut)
# DATABASE_URL par défaut : sqlite:///./dentscope.db (fichier créé à la racine de backend/)
# Pour PostgreSQL : définir DATABASE_URL dans .env (voir .env.example)
uvicorn main:app --reload
```

- Docs : http://localhost:8000/docs  
- API : http://localhost:8000/api/v1  

## Endpoints principaux

| Préfixe | Description |
|--------|-------------|
| `POST /api/v1/auth/login` | Login (email, password) → access_token, refresh_token |
| `POST /api/v1/auth/refresh` | Refresh token → nouvel access_token |
| `GET /api/v1/auth/me` | Utilisateur courant (Bearer) |
| `POST /api/v1/auth/register` | Création utilisateur (admin) |
| `GET/POST/PATCH /api/v1/patients` | CRUD patients |
| `GET/POST/PATCH /api/v1/rendez-vous` | RDV + `POST .../annuler` (pas de suppression) |
| `GET/POST/PATCH /api/v1/actes` | Nomenclature actes |
| `GET/POST/PATCH /api/v1/devis` | Devis et lignes |
| `GET/POST /api/v1/paiements` | Paiements + traitements réalisés |

## Règles métier intégrées

- **RDV** : pas de suppression physique ; annulation = statut `annule` + motif.
- **Patient** : mise à jour tracée (audit log).
- **Acte** : désactivation (`actif=False`) au lieu de suppression si utilisé.
- **Devis** : totaux calculés à la création si non fournis ; tarifs figés à l’édition.

## Configuration

Variables d’environnement (optionnel, fichier `.env`) : `DATABASE_URL` (défaut : `sqlite:///./dentscope.db` pour le dev local), `SECRET_KEY`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `CORS_ORIGINS`, etc. Voir `app/core/config.py` et `.env.example`.
