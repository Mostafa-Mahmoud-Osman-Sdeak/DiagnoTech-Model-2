# lightweight predictor: same model exported to ONNX, runs without torch
# used on small cloud plans; output shape matches inference.py exactly
import io
import json
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image, UnidentifiedImageError

DISCLAIMER = ("This application is an AI-assisted research tool. It is not a substitute for professional "
              "medical evaluation or a final medical diagnosis.")
DISCLAIMER_AR = "هذا التطبيق أداة بحثية مدعومة بالذكاء الاصطناعي، ولا يغني عن التقييم الطبي المتخصص أو التشخيص الطبي النهائي."
GUIDANCE_EN = "Please share these results with a qualified physician or radiologist for proper interpretation."
GUIDANCE_AR = "يرجى عرض هذه النتائج على طبيب مختص أو أخصائي أشعة لتفسيرها بشكل صحيح."
ALLOWED_FORMATS = {"PNG", "JPEG", "MPO", "BMP", "TIFF"}


class DiagnoTechOnnxPredictor:
    def __init__(self, project_dir=None):
        root = Path(project_dir) if project_dir else Path(__file__).resolve().parent.parent
        self.config_dir = root / "config"
        self.members = [(root / "checkpoints" / "model_b0.onnx", (320, 320), 0.35),
                        (root / "checkpoints" / "model_b3.onnx", (384, 384), 0.65)]
        self.onnx_path = self.members[0][0]
        for p in [self.onnx_path, self.config_dir / "model_config.json", self.config_dir / "thresholds.json",
                  self.config_dir / "class_labels.json"]:
            if not p.exists():
                raise FileNotFoundError(f"Required file missing: {p}")
        self.model_config = json.loads((self.config_dir / "model_config.json").read_text())
        labels = json.loads((self.config_dir / "class_labels.json").read_text(encoding="utf-8"))
        self.findings, self.display_names = labels["findings"], labels["display_names"]
        self.explanations = labels["explanations"]
        th = json.loads((self.config_dir / "thresholds.json").read_text())
        self.thresholds = np.array([th[f] for f in self.findings], dtype=np.float32)
        pre = self.model_config["preprocessing"]
        self.resize = tuple(pre["resize"])
        self.mean = np.array(pre["normalize_mean"], dtype=np.float32)
        self.std = np.array(pre["normalize_std"], dtype=np.float32)
        opts = ort.SessionOptions(); opts.intra_op_num_threads = 2
        self.sessions = []
        for path, size, w in self.members:
            sess = ort.InferenceSession(str(path), sess_options=opts, providers=["CPUExecutionProvider"])
            self.sessions.append((sess, sess.get_inputs()[0].name, size, w))
        self.device = "cpu (onnx ensemble B0+B3)"

    @staticmethod
    def load_image(data):
        try:
            img = Image.open(io.BytesIO(data))
            img.load()
        except (UnidentifiedImageError, OSError) as exc:
            raise ValueError("The uploaded file is not a valid image.") from exc
        if img.format and img.format not in ALLOWED_FORMATS:
            raise ValueError(f"Unsupported image format: {img.format}")
        return img.convert("RGB")

    def predict_proba(self, img):
        total = None
        for sess, input_name, size, w in self.sessions:
            x = np.asarray(img.convert("RGB").resize(size, Image.BILINEAR), dtype=np.float32) / 255.0
            x = (x - self.mean) / self.std
            x = np.transpose(x, (2, 0, 1))[None].astype(np.float32)
            probs = []
            for inp in (x, x[:, :, :, ::-1].copy()):
                logits = sess.run(None, {input_name: inp})[0][0]
                probs.append(1.0 / (1.0 + np.exp(-logits)))
            member = (probs[0] + probs[1]) / 2.0
            total = w * member if total is None else total + w * member
        return total

    def predict(self, data, top_k=3):
        img = self.load_image(data)
        probs = self.predict_proba(img)
        ratio = probs / self.thresholds
        all_findings = []
        for i, name in enumerate(self.findings):
            all_findings.append({"finding": name, "display_name": self.display_names[i], "score": float(probs[i]),
                                 "threshold": float(self.thresholds[i]), "detected": bool(probs[i] >= self.thresholds[i]),
                                 "explanation_en": self.explanations[name]["en"], "explanation_ar": self.explanations[name]["ar"],
                                 "explanation_detailed_en": self.explanations[name].get("detailed_en", ""),
                                 "explanation_detailed_ar": self.explanations[name].get("detailed_ar", "")})
        order = np.argsort(-ratio)
        detected = [all_findings[i] for i in order if all_findings[i]["detected"]]
        top = [all_findings[i] for i in order[:top_k]]
        if detected:
            msg_en = f"{len(detected)} finding(s) detected above the model's thresholds."
            msg_ar = f"تم رصد {len(detected)} نتيجة/نتائج تتجاوز عتبات النموذج."
        else:
            msg_en = ("No finding was detected above the model's thresholds. This does not confirm that the image is "
                      "healthy; a professional evaluation is still required.")
            msg_ar = "لم يتم رصد أي نتيجة تتجاوز عتبات النموذج. هذا لا يؤكد أن الصورة سليمة، ولا يزال التقييم الطبي المتخصص مطلوبا."
        return {"detected_findings": detected, "top_findings": top, "all_findings": all_findings,
                "message_en": msg_en, "message_ar": msg_ar, "guidance_en": GUIDANCE_EN, "guidance_ar": GUIDANCE_AR,
                "disclaimer": DISCLAIMER, "disclaimer_ar": DISCLAIMER_AR}
