#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"

cd "$root/backend"
./.venv/bin/python -m alembic upgrade head
./.venv/bin/python -m app.seed

./.venv/bin/python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
BE_PID=$!
trap 'kill $BE_PID 2>/dev/null || true' EXIT

cd "$root/frontend"
npm run dev
