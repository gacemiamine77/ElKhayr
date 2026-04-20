# ElKhayr — Démarrage développement (Phase 3)

Ce dépôt contient le **socle backend MVP** pour la plateforme de gestion de cheptel.

## Contenu livré

- API FastAPI initiale (`backend/app/main.py`)
- Configuration via variables d'environnement (`backend/app/config.py`)
- Modèle de données SQLAlchemy pour:
  - utilisateurs + rôles (RBAC),
  - animaux,
  - événements vétérinaires,
  - blocage sanitaire des éleveurs,
  - transactions achat/vente.
- Authentification JWT:
  - `POST /api/v1/auth/register`
  - `POST /api/v1/auth/login`
  - `GET /api/v1/auth/me`
- Endpoints métier protégés par rôles
- Migrations Alembic (`backend/alembic` + première migration `0001_initial`)

## Variables d'environnement (exemple)

Créer `backend/.env`:

```env
APP_NAME=ElKhayr Cheptel API
APP_VERSION=0.3.0
DATABASE_URL=sqlite:///./cheptel.db
SECRET_KEY=change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

## Lancer localement

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

## Exécuter les tests

```bash
cd backend
pytest
```

## Prochaine étape proposée

1. Rotation des clés JWT + gestion refresh token.
2. Audit trail métier (qui a modifié quoi/quand).
3. Workflow vétérinaire renforcé (preuves, pièces jointes, audit).
4. Préparer OpenAPI contract-first pour Android + Dashboard.
