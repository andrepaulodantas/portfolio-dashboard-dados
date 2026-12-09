#!/usr/bin/env bash
# Sobe o ambiente local: venv, ETL, API e painel.
set -euo pipefail
set -m

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PY="${PYTHON:-python3}"

"$PY" - <<'PY'
import sys
if sys.version_info < (3, 11):
    raise SystemExit("Python 3.11 ou superior é necessário.")
PY

if [[ ! -d .venv ]]; then
  "$PY" -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e "./backend[dev]"

python -m aurora.pipeline

if [[ ! -d frontend/node_modules ]]; then
  npm install --prefix frontend
fi

API_PID=""
WEB_PID=""

stop_pid() {
  local pid="$1"
  if [[ -z "${pid}" ]]; then return; fi
  kill -- "-${pid}" 2>/dev/null || kill "${pid}" 2>/dev/null || true
}

cleanup() {
  stop_pid "${WEB_PID}"
  stop_pid "${API_PID}"
}
trap cleanup EXIT INT TERM

uvicorn aurora.api.main:app --host 127.0.0.1 --port 8000 &
API_PID=$!

(
  cd "$ROOT/frontend"
  npm run dev
) &
WEB_PID=$!

echo "API     http://127.0.0.1:8000/docs"
echo "Painel  http://127.0.0.1:3000"
echo "Encerre com Ctrl+C."

wait -n
status=$?
cleanup
API_PID=""
WEB_PID=""
exit "$status"
