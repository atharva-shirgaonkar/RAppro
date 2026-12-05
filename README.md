# RA Artwork Approval Portal

Initial scaffold for the internal artwork approval service. The backend uses FastAPI, SQLAlchemy 2, Alembic and PostgreSQL.

## Start PostgreSQL

From the repository root:

```bash
docker compose up -d postgres
```

## Set up the backend

```bash
cd backend
python -m venv .venv
```

Activate it with `source .venv/bin/activate` on macOS/Linux or `.venv\Scripts\Activate.ps1` in PowerShell, then:

```bash
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and adjust values if needed. The defaults match `docker-compose.yml`.

## Run migrations and server

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

The health endpoint is `http://localhost:8000/api/health`. It executes `SELECT 1` against PostgreSQL and returns `{"status":"ok","db":"connected"}` when connected.

## Run tests

```bash
pytest
```
