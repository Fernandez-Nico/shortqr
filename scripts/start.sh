#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

if [ ! -d ".venv" ]; then
  echo "Creando entorno virtual en Linux..."
  python3 -m venv .venv
fi

source .venv/bin/activate
pip install -r requirements.txt
echo "Iniciando servidor en http://127.0.0.1:8000 ..."
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000