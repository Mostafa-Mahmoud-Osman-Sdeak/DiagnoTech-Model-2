# DiagnoTech – Model 2

Multi-label chest X-ray analysis for 14 NIH ChestX-ray14 findings using an EfficientNet-B0 + EfficientNet-B3 ensemble (PyTorch), with a Streamlit interface and a FastAPI prediction service.

> This application is an AI-assisted research tool. It is not a substitute for professional medical evaluation or a final medical diagnosis.

## Findings
Atelectasis, Cardiomegaly, Effusion, Infiltration, Mass, Nodule, Pneumonia, Pneumothorax, Consolidation, Edema, Emphysema, Fibrosis, Pleural Thickening, Hernia. "No Finding" is not a class; it is the absence of all 14 labels.

## Project structure
```
DiagnoTech_Model_2/
  notebook/DiagnoTech_Model_2.ipynb
  checkpoints/best_model.pth, last_checkpoint.pth
  config/model_config.json, thresholds.json, class_labels.json, preprocessing_config.json
  deployment/inference.py, app.py, api.py, requirements.txt, README.md
  results/metrics, confusion_matrices, plots, predictions
  training_history/history.csv, history.json
  summary/summary.csv, summary.json, summary.txt, evaluation_report.txt
```

## 1. Train on Kaggle
1. Create a Kaggle Notebook, enable GPU (T4 x2 or P100) and Internet (for ImageNet weights).
2. Add Data → `nih-chest-xrays/data` (NIH ChestX-ray14).
3. Upload `DiagnoTech_Model_2.ipynb` and Run All. Outputs go to `/kaggle/working/DiagnoTech_Model_2/`.
4. Upload the `deployment/` folder as a Kaggle Dataset and attach it so the deployment-test cells can import it (or copy the files manually into `/kaggle/working/DiagnoTech_Model_2/deployment/`).

### Resuming after a disconnect
`/kaggle/working` is not permanent. Use Save Version (with outputs), then on the Output tab choose New Dataset to publish `checkpoints/`. In the next session attach that dataset; the notebook finds `last_checkpoint.pth` anywhere under `/kaggle/input` and continues from the next epoch with optimizer, scheduler, scaler, history and RNG states restored.

## 2. Model setup
Download `DiagnoTech_Model_2_Final.zip` from the notebook output and unzip. `inference.py` expects `../checkpoints/best_model.pth` and `../config/*.json` relative to `deployment/`. No retraining is required.

## 3. Cloud deployment (Microsoft Azure)

The project runs on **Azure App Service** (Linux, Python 3.11), deployed directly
from the GitHub repository — every push to GitHub is published to Azure automatically.

- Dependencies install at deploy time from the root `requirements.txt`
  (Oryx build automation, app setting `SCM_DO_BUILD_DURING_DEPLOYMENT=1`).
- Startup command (Configuration → General settings → Startup Command):
  `python -m uvicorn main:app --app-dir deployment --host 0.0.0.0 --port 8000`
- `deployment/main.py` serves the API and the front-end page from the same URL.
- Live site: `https://diagnotech-model-2.azurewebsites.net`
  (replace if the Web App name changed at creation).
- Arabic step-by-step: `docs/cloud_deploy_ar.md`.

## 4. API
| Method | Path | Description |
|---|---|---|
| GET | /health | Model status and device |
| GET | /labels | Findings and thresholds |
| POST | /predict | multipart `file` (PNG/JPEG ≤15 MB); `?include_scores=true` adds raw scores for developers |

Example request:
```bash
curl -X POST "https://diagnotech-model-2.azurewebsites.net/predict" -F "file=@chest.png;type=image/png"
```
Response shape (values depend on your trained model):
```json
{
  "success": true,
  "filename": "chest.png",
  "detected_findings": [{"finding": "Effusion", "display_name": "Effusion", "detected": true,
                         "explanation_en": "...", "explanation_ar": "..."}],
  "top_findings": [...],
  "all_findings": [... 14 items ...],
  "message_en": "1 finding(s) detected above the model's thresholds.",
  "message_ar": "...",
  "guidance_en": "...", "guidance_ar": "...",
  "disclaimer": "This application is an AI-assisted research tool. ..."
}
```
Errors: 400 invalid/empty image, 413 too large, 415 wrong content type, 503 model not loaded, 500 inference failure.

## 5. Notes for the cloud setup
- The ~28 MB model file (`checkpoints/best_model.pth`) is committed to the GitHub
  repo directly (under GitHub's 100 MB per-file limit); it cannot be added through
  the GitHub web upload (25 MB limit), so push it with git or the API.
- `app.py` (Streamlit) is kept as a quick demo alternative; the Azure entry point
  is `main.py`, which serves the FastAPI API plus the `frontend/` page.
- After each deploy, verify `GET /health` returns `"model_loaded": true` and run
  one `/predict` test image before presenting.

## Limitations
NIH labels are NLP-extracted and noisy; 320×320 input may miss small lesions; single-source data needs external validation; Grad-CAM is qualitative. Not a medical device.
