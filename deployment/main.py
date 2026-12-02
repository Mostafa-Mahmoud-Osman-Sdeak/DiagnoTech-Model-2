# entry point: API routes from api.py + front-end page served at /
from pathlib import Path

from fastapi.staticfiles import StaticFiles

from api import app

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="static")
