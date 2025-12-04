CPQ Service (FastAPI + SQLModel)

Quickstart (PowerShell):

# create virtual env and install
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install fastapi uvicorn sqlmodel

# Run the service
$env:PYTHONPATH = "."
uvicorn app.main:app --reload --port 8001

Open http://127.0.0.1:8001/docs for interactive API docs.

Notes:
- This is a minimal scaffold for development. It uses SQLite by default and creates tables on startup.
- For production, replace SQLite with a managed DB and use proper migrations (alembic) and secrets management.
