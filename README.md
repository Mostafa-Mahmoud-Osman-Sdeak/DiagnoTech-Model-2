# DiagnoTech – Model 2 (Chest X-ray AI)

Multi-label chest X-ray analysis for 14 findings (ensemble of EfficientNet-B0 + EfficientNet-B3 trained on NIH ChestX-ray14).
Part of the DiagnoTech graduation project. Research demo only — not a medical device.

**Test results:** macro ROC AUC 0.8223 · macro F1@0.5 0.3068 · ensemble val macro AUC 0.8475 (B0 0.8122 + B3 0.8134, weights 0.35/0.65, hflip TTA) (test set: 25,596 images)

> **الـ API فين؟** افتح ملف [`API_HERE.md`](API_HERE.md) — فيه اللينك الحي، ومكان الـ API، وإزاي تغيّر فيه أو توصّل صفحتك بيه.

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

## Deploy on Microsoft Azure

This project runs on **Azure App Service**, deployed directly from this GitHub repo —
every push to GitHub is published to Azure automatically.

- Runtime: Linux, Python 3.11. Dependencies install from the root `requirements.txt`
  (App Service build automation / Oryx, `SCM_DO_BUILD_DURING_DEPLOYMENT=1`).
- Startup command: `python -m uvicorn main:app --app-dir deployment --host 0.0.0.0 --port 8000`
- `deployment/main.py` serves the API and the front-end page from the same URL.
- API docs on the live site: `https://diagnotech-model-2-b7cxe5hbgcd8c3e4.italynorth-01.azurewebsites.net/docs`

Details (Arabic): `docs/cloud_deploy_ar.md`.

## API summary

- `GET /health` → model status
- `GET /labels` → the 14 findings + thresholds
- `POST /predict` → multipart field `file` (PNG/JPEG/BMP/TIFF, max 15 MB)

Full contract: `docs/API_CONTRACT.md`.
