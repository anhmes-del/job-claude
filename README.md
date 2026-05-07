# Wind Site Manager Ops

A personal AI career operating system for senior windfarm construction professionals based in Vietnam, targeting roles across VN, TH, PH, TW, AU.

It turns your real EPC project evidence — foundation disputes, anchor-bolt cases, contractor claims, COD recovery, board reporting — into job opportunities, ATS resumes, STAR interview answers, salary intelligence, and company intelligence.

> **Modules**
> 1. Evidence Brain · 2. Job Scanner · 3. Fit Engine · 4. Resume Engine
> 5. Interview War Room · 6. Salary Intelligence · 7. Company Intelligence · 8. Dashboard

---

## Stack

| Layer       | Tech                                                           |
|-------------|----------------------------------------------------------------|
| Frontend    | TypeScript · React 18 · Vite · Tailwind · Zustand · React Query · Recharts |
| Backend     | Python 3.11 · FastAPI · Pydantic v2 · SQLAlchemy 2 · Alembic   |
| Database    | PostgreSQL 16 · pgvector                                       |
| AI          | Ollama (local) · OpenAI-compatible · DeepSeek (optional)       |
| Embeddings  | sentence-transformers (`bge-small-en-v1.5`) or Ollama embeddings |
| Scrapers    | Playwright (Chromium)                                          |
| Parsing     | PyMuPDF, python-docx, openpyxl, Tesseract OCR                  |

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for module map and data flow.

---

## Quick start (local — Windows)

Prereqs: Python 3.11+, Node 20+, PostgreSQL 16 with `pgvector` (or Docker), Tesseract OCR.

```powershell
# 1) Install backend + frontend deps
.\scripts\install.ps1

# 2) Make sure Postgres is reachable at the URL in backend/.env
#    (Docker: docker run --name wsmo-pg -e POSTGRES_USER=wsmo -e POSTGRES_PASSWORD=wsmo -e POSTGRES_DB=wsmo -p 5432:5432 pgvector/pgvector:pg16)

# 3) Run dev servers (backend + frontend together)
.\scripts\run-dev.ps1
```

Open <http://localhost:5173> and log in:

* email: `anh@windsiteops.local`
* password: `wsmo-change-me`

The seeder pre-populates the 7 project cases as evidence, sample jobs across VN/TH/PH/TW/AU, salary benchmarks, OEM/developer/EPC companies, and one STAR story per theme.

## Quick start (Docker)

```bash
docker compose -f docker/docker-compose.yml up --build
```

* App: <http://localhost:8080>
* API: <http://localhost:8000>
* DB:  `localhost:5432` (user/pass `wsmo` / `wsmo`)

## Tests

```powershell
.\scripts\test.ps1     # unit tests only — no DB required
```

## Folder layout

```
backend/                FastAPI service
  app/
    api/routes/         REST routes per module
    core/               config, security, logging
    db/                 SQLAlchemy session, base
    models/             ORM models
    schemas/            Pydantic schemas
    services/
      ai/               Ollama, OpenAI-compatible, embeddings, LLM dispatcher
      parsers/          PDF / DOCX / XLSX / OCR
      fit/              Fit engine
      resume/           Resume / cover / pitch / LinkedIn
      interview/        STAR generator
      salary/           Benchmarks
      company/          Signal scoring
      scrapers/         LinkedIn, VietnamWorks, TopCV, CareerBuilder, OEM career pages
    workers/            In-process queue
  alembic/              Migrations
  tests/                Unit + integration tests
frontend/               Vite + React SPA (Palantir-inspired dark)
docker/                 Dockerfiles + compose
scripts/                install / run / seed / test
seed/                   JSON seed (evidence, jobs, companies)
docs/                   Architecture / install / run
```

## API

* `POST /api/auth/register` — create local account
* `POST /api/auth/login` — get JWT
* `POST /api/evidence/upload` — multipart file ingest (PDF/DOCX/XLSX/image)
* `POST /api/evidence/search` — semantic search via pgvector
* `POST /api/jobs/scrape` — fan-out scrapers across selected sources/countries
* `POST /api/fit/score` — score one job (0–100, with breakdown + explanation)
* `POST /api/resume/generate` — `kind: resume | cover_letter | pitch | linkedin`
* `POST /api/interview/star` — themed STAR story
* `GET  /api/salary` — salary benchmarks
* `GET  /api/companies` — companies with hiring/financial/expansion/risk signals
* `GET  /api/dashboard` — Palantir-style mission overview

Full schemas at <http://localhost:8000/docs>.

## Privacy

The system is **local-first**. Files stay on your disk under `STORAGE_DIR`. AI runs against Ollama by default; remote keys (OpenAI / DeepSeek) are opt-in via `backend/.env`.

## License

MIT — for personal career use.
