# DiagnoTech Model 2 API - the frontend talks to the model from here
import os

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# MODEL_BACKEND=onnx runs the lightweight export (small cloud plans);
# default is the full PyTorch model. Same endpoints and response either way.
if os.getenv("MODEL_BACKEND") == "onnx":
    from inference_onnx import DiagnoTechOnnxPredictor as DiagnoTechPredictor, DISCLAIMER
else:
    from inference import DiagnoTechPredictor, DISCLAIMER

# max image size 15 MB
MAX_BYTES = 15 * 1024 * 1024
ALLOWED_TYPES = {"image/png", "image/jpeg", "image/jpg", "image/bmp", "image/tiff"}

app = FastAPI(title="DiagnoTech Model 2 API", version="1.0.0",
              description="Multi-label chest X-ray analysis (14 findings). " + DISCLAIMER)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# load the model once when the server starts
predictor = None
load_error = None
try:
    predictor = DiagnoTechPredictor()
except Exception as exc:
    load_error = str(exc)


# health check, frontend uses it to show server status
@app.get("/health")
def health():
    return {"status": "ok" if predictor else "model_not_loaded", "model_loaded": predictor is not None,
            "device": str(predictor.device) if predictor else None, "num_findings": 14, "error": load_error}


# list of the 14 findings
@app.get("/labels")
def labels():
    if predictor is None:
        raise HTTPException(503, f"Model not loaded: {load_error}")
    return {"findings": predictor.findings, "thresholds": dict(zip(predictor.findings, predictor.thresholds.tolist()))}


# main endpoint: receive xray image, return prediction
@app.post("/predict")
async def predict(file: UploadFile = File(...), include_scores: bool = False):
    if predictor is None:
        raise HTTPException(503, f"Model not loaded: {load_error}")
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(415, f"Unsupported content type '{file.content_type}'. Upload PNG or JPEG.")
    data = await file.read()
    if not data:
        raise HTTPException(400, "Empty file.")
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "File exceeds 15 MB.")
    try:
        result = predictor.predict(data)
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    except Exception as exc:
        raise HTTPException(500, f"Inference failed: {exc}")
    # hide scores by default, UI shows detected / not detected only
    if not include_scores:
        for group in ("detected_findings", "top_findings", "all_findings"):
            for f in result[group]:
                f.pop("score", None)
                f.pop("threshold", None)
    return JSONResponse({"success": True, "filename": file.filename, **result})
