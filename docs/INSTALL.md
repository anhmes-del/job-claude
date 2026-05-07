# Install guide

## Prereqs

* Python **3.11+**
* Node **20+**
* PostgreSQL **16** with `pgvector` extension installed
* Tesseract OCR (Windows: `choco install tesseract`)
* Optional: Docker Desktop, Ollama (`ollama pull llama3.1:8b nomic-embed-text`)

## Local install (Windows PowerShell)

```powershell
git clone <this repo>
cd "internet app claude"

# Install Python venv + node modules + Playwright Chromium
.\scripts\install.ps1
```

The installer:

1. creates `backend/.venv`
2. installs `requirements-dev.txt`
3. installs Playwright Chromium
4. copies `backend/.env.example` to `backend/.env`
5. installs `frontend/node_modules`

Edit `backend/.env`:

* `APP_SECRET` — set to a long random string
* `DATABASE_URL` — point to your Postgres
* `AI_PROVIDER` — `ollama` (default), `openai`, or `deepseek`

## Database

If you don't already have Postgres + pgvector:

```powershell
docker run -d --name wsmo-pg `
  -e POSTGRES_USER=wsmo -e POSTGRES_PASSWORD=wsmo -e POSTGRES_DB=wsmo `
  -p 5432:5432 pgvector/pgvector:pg16
```

Then run migrations + seed:

```powershell
cd backend
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m app.seed
```

## Run

```powershell
.\scripts\run-dev.ps1
```

* Frontend: <http://localhost:5173>
* Backend:  <http://localhost:8000/docs>
