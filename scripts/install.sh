#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
echo "Wind Site Manager Ops install — root: $root"

cd "$root/backend"
[ -d .venv ] || python3 -m venv .venv
./.venv/bin/python -m pip install --upgrade pip
./.venv/bin/python -m pip install -r requirements-dev.txt
./.venv/bin/python -m playwright install chromium || true
[ -f .env ] || cp .env.example .env

cd "$root/frontend"
npm install --no-audit --no-fund

echo "Install complete. Next: scripts/run-dev.sh"
