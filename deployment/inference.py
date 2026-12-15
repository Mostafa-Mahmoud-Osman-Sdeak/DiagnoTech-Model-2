# prediction code: load model, prepare image, run inference, gradcam
import io
import json
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image, UnidentifiedImageError
from torchvision import models, transforms

DISCLAIMER = ("This application is an AI-assisted research tool. It is not a substitute for professional "
              "medical evaluation or a final medical diagnosis.")
DISCLAIMER_AR = "هذا التطبيق أداة بحثية مدعومة بالذكاء الاصطناعي، ولا يغني عن التقييم الطبي المتخصص أو التشخيص الطبي النهائي."
GUIDANCE_EN = "Please share these results with a qualified physician or radiologist for proper interpretation."
GUIDANCE_AR = "يرجى عرض هذه النتائج على طبيب مختص أو أخصائي أشعة لتفسيرها بشكل صحيح."
ALLOWED_FORMATS = {"PNG", "JPEG", "MPO", "BMP", "TIFF"}


# same architecture used in training
class DiagnoTechEfficientNet(nn.Module):
    def __init__(self, num_classes=14, dropout=0.3):
        super().__init__()
        self.backbone = models.efficientnet_b0(weights=None)
        in_features = self.backbone.classifier[1].in_features
        self.backbone.classifier = nn.Sequential(nn.Dropout(dropout), nn.Linear(in_features, num_classes))

    def forward(self, x):
        return self.backbone(x)


# loads best_model.pth + config files and runs prediction
class DiagnoTechPredictor:
    def __init__(self, project_dir=None, device=None):
        root = Path(project_dir) if project_dir else Path(__file__).resolve().parent.parent
        self.config_dir, self.ckpt_path = root / "config", root / "checkpoints" / "best_model.pth"
        for p in [self.ckpt_path, self.config_dir / "model_config.json", self.config_dir / "thresholds.json",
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
        self.image_size = pre["image_size"]
        # same preprocessing as validation in training (resize 320 + imagenet normalize)
        self.transform = transforms.Compose([transforms.Resize(tuple(pre["resize"])), transforms.ToTensor(),
                                             transforms.Normalize(pre["normalize_mean"], pre["normalize_std"])])
        self.device = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))
        self.model = DiagnoTechEfficientNet(len(self.findings), self.model_config.get("dropout", 0.3))
        state = torch.load(self.ckpt_path, map_location=self.device, weights_only=True)
        state = state.get("model_state_dict", state)
        if state and not next(iter(state)).startswith("backbone."):
            state = {"backbone." + k: v for k, v in state.items()}
        self.model.load_state_dict(state)
        self.model.to(self.device).eval()

    # open image bytes and check the format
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

    def _tensor(self, img):
        return self.transform(img.convert("RGB")).unsqueeze(0).to(self.device)

    @torch.no_grad()
    def predict_proba(self, img):
        return torch.sigmoid(self.model(self._tensor(img)))[0].cpu().numpy()

    # returns detected findings + top 3 + all 14 with explanations
    def predict(self, data, top_k=3):
        img = self.load_image(data)
        probs = self.predict_proba(img)
        # rank by how far the score is above its threshold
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

    # heatmap of the regions that pushed the score up
    def gradcam(self, img, class_idx):
        store = {}
        layer = self.model.backbone.features[-1]
        h1 = layer.register_forward_hook(lambda m, i, o: store.__setitem__("a", o))
        h2 = layer.register_full_backward_hook(lambda m, gi, go: store.__setitem__("g", go[0]))
        try:
            x = self._tensor(img).requires_grad_(True)
            self.model.zero_grad()
            self.model(x)[0, class_idx].backward()
            w = store["g"].mean(dim=(2, 3), keepdim=True)
            cam = F.relu((w * store["a"]).sum(1, keepdim=True))
            cam = F.interpolate(cam, size=(self.image_size, self.image_size), mode="bilinear", align_corners=False)[0, 0]
            cam = ((cam - cam.min()) / (cam.max() - cam.min() + 1e-8)).detach().cpu().numpy()
        finally:
            h1.remove(); h2.remove()
        import matplotlib.cm as cm
        base = np.asarray(img.convert("RGB").resize((self.image_size, self.image_size)), dtype=np.float32) / 255.0
        heat = cm.jet(cam)[..., :3]
        overlay = np.clip(0.55 * base + 0.45 * heat, 0, 1)
        return (heat * 255).astype(np.uint8), (overlay * 255).astype(np.uint8)
