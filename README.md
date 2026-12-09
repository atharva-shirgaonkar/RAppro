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

Activate the environment with the command for your shell:

```bash
source .venv/bin/activate
```

```powershell
.\.venv\Scripts\Activate.ps1
```

Install requirements:

```bash
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and adjust values if needed. The defaults match `docker-compose.yml`.

```powershell
Copy-Item .env.example .env
```

Set a long, unique `SECRET_KEY` in `.env` before running with an `APP_ENV` other than `development`. The app refuses to start in other environments if the key is still the placeholder or shorter than 32 characters.

## Run migrations and server

```bash
python -m alembic upgrade head
uvicorn app.main:app --reload
```

To verify that the initial migration can be cleanly removed and reapplied, run this from `backend` with PostgreSQL running:

```bash
python -m alembic downgrade base
python -m alembic upgrade head
```

To check that the migration matches the models, generate an autogenerate revision:

```bash
python -m alembic revision --autogenerate -m "check model drift"
```

When there is no schema drift, the generated migration's `upgrade()` and `downgrade()` contain only `pass`. Remove that temporary revision afterward.

The health endpoint is `http://localhost:8000/api/health`. It executes `SELECT 1` against PostgreSQL and returns `{"status":"ok","db":"connected"}` when connected.

## Bootstrap an administrator

From the `backend` directory, create the first administrator. The CLI prompts for the password twice and never accepts it as a command-line argument:

```powershell
python -m app.scripts.create_admin --email admin@example.com --full-name "Portal Admin"
```

The administrator can sign in at `POST /api/auth/login` using form fields `username` (email) and `password`.

## Run tests

Tests use a separate PostgreSQL database named `ra_portal_test`. Create it once after starting Postgres:

```powershell
docker compose exec postgres psql -U ra_portal -d postgres -c "CREATE DATABASE ra_portal_test"
```

The `.env.example` file sets `TEST_DATABASE_URL` to that database. Pytest migrates it to the latest schema once per test session and clears its tables between tests. The test database must be dedicated to tests because those tables are truncated.

```bash
python -m pytest
```
So
this 
is 
just 
for 
commit
and 
nothing 
else 
and 
 am 
 i 
 not 
 happy 
 with 
 it