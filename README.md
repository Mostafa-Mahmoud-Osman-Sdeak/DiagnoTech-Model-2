# DiagnoTech – Model 2 (Chest X-ray AI)

Multi-label chest X-ray analysis for 14 findings (DenseNet121 trained on NIH ChestX-ray14).
Part of the DiagnoTech graduation project. Research demo only — not a medical device.

**Test results:** macro ROC AUC 0.7900 · label accuracy 86.87% · macro F1 0.3124 (test set: 25,596 images)

## Repository map — who edits what

| Folder | What is inside | Who edits it |
|---|---|---|
| `frontend/` | The web page (`index.html`) + UI/UX guide | Front-end / UI-UX team |
| `deployment/` | FastAPI back-end (`api.py`), model inference (`inference.py`), Streamlit demo (`app.py`) | Back-end / AI team |
| `checkpoints/` | Trained model weights (`best_model.pth`) | AI team (replace to upgrade the model) |
| `config/` | Model config, class labels, per-finding thresholds | AI team |
| `notebook/` | Full training notebook with outputs (Kaggle) | AI team |
| `results/` | Metrics, plots, confusion matrices, Grad-CAM examples | Reference only |
| `summary/` | Final evaluation reports | Reference only |
| `docs/` | API contract + integration and deployment guides (Arabic) | Everyone — read first |

## How the parts connect

The front-end never talks to the model directly. Everything goes through the API:

```
frontend/index.html  --(POST /predict)-->  deployment/api.py  -->  deployment/inference.py  -->  checkpoints/best_model.pth
```

- Change the page design freely — just keep the `/predict` request shape (see `docs/API_CONTRACT.md`).
- Change the model or preprocessing in `inference.py`, or swap `best_model.pth` — the page keeps working.
- Tune detection sensitivity in `config/thresholds.json` — no retraining needed.
- Add new endpoints (e.g. Login/Register) in `api.py` — see `docs/integration_guide_ar.md`.

## Run locally

```bash
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r deployment\requirements.txt   # Windows
cd deployment
..\.venv\Scripts\python.exe -m uvicorn api:app --port 8000
```

Then open `frontend/index.html` in the browser. API docs: http://127.0.0.1:8000/docs

## Deploy on Azure

Azure App Service (Linux, Python 3.11) can host the API from this repo:
startup command `uvicorn api:app --host 0.0.0.0 --port 8000` with working directory `deployment/`.
Point `API_BASE` in `frontend/index.html` to the Azure URL. Details: `docs/cloud_deploy_ar.md`.

## API summary

- `GET /health` → model status
- `GET /labels` → the 14 findings + thresholds
- `POST /predict` → multipart field `file` (PNG/JPEG/BMP/TIFF, max 15 MB)

Full contract: `docs/API_CONTRACT.md`.
