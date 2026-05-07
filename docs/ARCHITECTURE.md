# WIND SITE MANAGER OPS — Architecture

Personal AI career operating system for senior windfarm construction professionals.

## Stack
- **Frontend**: TypeScript, React 18, Vite 5, Tailwind 3, Zustand, React Query, Recharts, React Router
- **Backend**: Python 3.11, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic
- **DB**: PostgreSQL 16 + pgvector
- **AI**: Ollama (local), OpenAI-compatible API, optional DeepSeek
- **Scrape**: Playwright (Chromium)
- **Parse**: PyMuPDF (PDF), python-docx (DOCX), openpyxl (XLSX), Pillow + pytesseract (OCR)
- **Embed**: BAAI/bge-small-en (via sentence-transformers) or Ollama nomic-embed-text

## Modules
1. **Evidence Brain** — file ingest → OCR → chunk → embed → tag → vector search
2. **Job Scanner** — Playwright scrapers for LinkedIn, VietnamWorks, TopCV, CareerBuilder, company pages
3. **Fit Engine** — weighted evidence scoring vs. job description (0–100 with explanation)
4. **Resume Engine** — ATS CV, cover letter, recruiter pitch, LinkedIn summary generators
5. **Interview War Room** — STAR answer generator + voice practice
6. **Salary Intelligence** — VN/TH/PH/TW/AU benchmark database
7. **Company Intelligence** — developer/EPC/OEM analysis with hiring/financial/risk signals
8. **Dashboard** — Palantir-inspired dark theme overview

## Data flow
```
Files → Parsers → Chunks → Embeddings → pgvector
                                            ↓
Jobs → Scrapers → Normalised → Fit Engine → Score
                                            ↓
                          Resume / STAR / Application Tracker
```

## Layout
```
backend/   FastAPI service, models, AI services, scrapers, workers
frontend/  Vite SPA, React pages, components, store
docker/    Dockerfiles + compose
scripts/   install / run / seed
seed/      JSON seed data (evidence, jobs, companies)
docs/      Architecture, install, run guides
```

## Auth
Local single-user account stored in `users` table. JWT issued on login with HS256. No external IdP.

## Concurrency
- Background ingestion via FastAPI `BackgroundTasks` for short jobs.
- A simple in-process queue (`workers/queue.py`) for heavier scrape/embed jobs, drained by a daemon.

## Privacy
All evidence stays on disk. AI calls default to local Ollama; remote keys are opt-in via `.env`.
