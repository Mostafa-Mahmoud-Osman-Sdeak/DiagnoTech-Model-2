# DiagnoTech – Model 2

Multi-label chest X-ray analysis for 14 NIH ChestX-ray14 findings using DenseNet121 (PyTorch), with a Streamlit interface and a FastAPI prediction service.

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

## 3. Local execution
```bash
cd DiagnoTech_Model_2/deployment
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py            # UI on http://localhost:8501
uvicorn api:app --port 8000     # API on http://localhost:8000/docs
```

## 4. API
| Method | Path | Description |
|---|---|---|
| GET | /health | Model status and device |
| GET | /labels | Findings and thresholds |
| POST | /predict | multipart `file` (PNG/JPEG ≤15 MB); `?include_scores=true` adds raw scores for developers |

Example request:
```bash
curl -X POST "http://localhost:8000/predict" -F "file=@chest.png;type=image/png"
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

## 5. Optional cloud hosting
- Streamlit Community Cloud / Hugging Face Spaces: push `deployment/`, `config/` and `checkpoints/best_model.pth` (use Git LFS for the ~28 MB model).
- Docker: `FROM python:3.11-slim`, copy the project, `pip install -r deployment/requirements.txt`, run `uvicorn api:app --host 0.0.0.0 --port 8000` from `deployment/`.
Cloud deployment is not included as tested in this package; verify after deploying.

## Limitations
NIH labels are NLP-extracted and noisy; 224×224 input may miss small lesions; single-source data needs external validation; Grad-CAM is qualitative. Not a medical device.
