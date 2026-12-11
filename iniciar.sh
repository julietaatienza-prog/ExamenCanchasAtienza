#!/usr/bin/env bash
# Equivalente de iniciar.bat para Mac / Linux.
cd "$(dirname "$0")"

[ -f backend/.env ] || cp backend/.env.example backend/.env
if [ ! -x backend/venv/bin/python ]; then
  python3 -m venv backend/venv && backend/venv/bin/pip install -r backend/requirements.txt || exit 1
fi
[ -d frontend/node_modules ] || (cd frontend && npm install)

(cd backend && venv/bin/python -m uvicorn src.app:app --reload --port 8000) &
BACK=$!
(cd frontend && npm run dev) &
FRONT=$!

trap 'kill $BACK $FRONT 2>/dev/null' EXIT INT TERM
echo "Backend: http://localhost:8000/docs  |  Frontend: http://localhost:3000  (Ctrl+C para frenar)"
wait
