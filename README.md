# DentScope

Application de gestion de cabinet dentaire : back-office (patients, rendez-vous, actes, devis, paiements, indicateurs, audit) et interface web/mobile.

## Structure du projet

- **backend/** — API REST FastAPI (SQLAlchemy, JWT, SQLite / PostgreSQL). Voir [backend/README.md](backend/README.md).
- **frontend/** — Interface React 19 + TypeScript + Vite 7, mobile via Capacitor. Voir [frontend/README.md](frontend/README.md).
- **docs/** — Documentation produit (inventaire concurrents, vision SaaS).

## Démarrage rapide

### Prérequis

- Python 3.11+ (backend)
- Node.js 18+ et npm (frontend)

### 1. Backend

```bash
cd backend
python -m venv venv
# Windows :
venv\Scripts\activate
# Linux / macOS :
# source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Éditer .env si besoin (SECRET_KEY, DATABASE_URL pour PostgreSQL)
uvicorn main:app --reload
```

- API : http://localhost:8000  
- Documentation : http://localhost:8000/docs  

Par défaut la base est SQLite (`sqlite:///./dentscope.db`). Pour créer le premier utilisateur (admin), appeler `POST /api/v1/auth/bootstrap` depuis les docs ou curl.

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

- Application : http://localhost:5173  
- Le proxy Vite envoie les requêtes `/api` vers le backend (port 8000).

### 3. Connexion

1. Si la base est vide : créer le premier admin via **POST /api/v1/auth/bootstrap** (docs Swagger).
2. Se connecter sur l’interface avec email / mot de passe.

## Configuration

- **Backend** : variables dans `backend/.env` (voir `backend/.env.example`). Principales : `DATABASE_URL`, `SECRET_KEY`, `CORS_ORIGINS`, `BOOTSTRAP_ENABLED`.
- **Frontend** : `frontend/.env` avec `VITE_API_URL` si l’API n’est pas servie au même hôte (défaut en dev : proxy vers `/api`).

## Licence et contribution

Projet interne. Voir les README de chaque sous-dossier pour les détails techniques.
