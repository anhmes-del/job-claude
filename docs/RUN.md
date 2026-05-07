# Run guide

## Dev (split processes)

Backend:

```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Frontend:

```powershell
cd frontend
npm run dev
```

Vite proxies `/api/*` → backend on port 8000.

## Dev (one command)

```powershell
.\scripts\run-dev.ps1
```

Starts the backend in a child process, then runs `vite` in the foreground.
Closing the foreground also stops the backend.

## Docker

```bash
docker compose -f docker/docker-compose.yml up --build
```

* `db` — Postgres 16 + pgvector
* `backend` — FastAPI on :8000 (auto-runs `alembic upgrade head` and `app.seed` on start)
* `frontend` — Nginx serving the built SPA on :8080, proxying `/api/*` to the backend service

## Common tasks

```powershell
# Add a new migration after model changes
cd backend
.\.venv\Scripts\python.exe -m alembic revision --autogenerate -m "describe change"
.\.venv\Scripts\python.exe -m alembic upgrade head

# Re-seed (idempotent — safe to re-run)
.\.venv\Scripts\python.exe -m app.seed

# Run unit tests
.\scripts\test.ps1
```

## Health

```bash
curl http://localhost:8000/health
```
