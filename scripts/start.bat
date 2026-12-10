@echo off
cd /d "%~dp0\.."

if not exist ".venv" (
    echo Creando entorno virtual en Windows...
    python -m venv .venv
)

call .venv\Scripts\activate.bat
pip install -r requirements.txt
echo Iniciando servidor en http://127.0.0.1:8000 ...
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000