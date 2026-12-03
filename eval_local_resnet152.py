import os
import sys
import time
import json
import numpy as np
import pandas as pd
import cv2
import torch
import torch.nn as nn
from torchvision import models, transforms
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, cohen_kappa_score

os.makedirs("outputs", exist_ok=True)
device = torch.device("cpu")

def apply_circular_crop_and_clahe(img_bgr, clip_limit=2.0, grid_size=(8, 8), use_clahe=True):
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    mask = gray > 10
    if mask.any():
        coords = np.argwhere(mask)
        y0, x0 = coords.min(axis=0)
        y1, x1 = coords.max(axis=0) + 1
        img_bgr = img_bgr[y0:y1, x0:x1]
    img_bgr = cv2.resize(img_bgr, (224, 224), interpolation=cv2.INTER_AREA)
    if use_clahe:
        lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
        l_chan, a_chan, b_chan = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=grid_size)
        l_eq = clahe.apply(l_chan)
        lab_eq = cv2.merge((l_eq, a_chan, b_chan))
        return cv2.cvtColor(lab_eq, cv2.COLOR_LAB2RGB)
    return cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)

test_df = pd.read_csv("data/labels/idrid_disease_grading_test.csv")
eval_tfm = transforms.Compose([
    transforms.ToPILImage(),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

print(f"Preloading {len(test_df)} official IDRiD test images...")
t0 = time.perf_counter()
imgs, labels = [], []
for _, row in test_df.iterrows():
    bgr = cv2.imread(row["image_path"])
    rgb = apply_circular_crop_and_clahe(bgr, use_clahe=True)
    imgs.append(eval_tfm(rgb))
    labels.append(int(row["retinopathy_grade"]))
X_test = torch.stack(imgs)
y_test = np.array(labels)
print(f"Preloaded {len(X_test)} images in {time.perf_counter()-t0:.2f}s")

# Load saved ResNet-152 checkpoint
ckpt_path = "models/checkpoints/resnet152_idrid_best.pth"
model = models.resnet152(weights=None)
model.fc = nn.Sequential(nn.Dropout(0.40), nn.Linear(model.fc.in_features, 5))
ckpt = torch.load(ckpt_path, map_location="cpu")
state = ckpt["model_state_dict"] if isinstance(ckpt, dict) and "model_state_dict" in ckpt else ckpt
model.load_state_dict(state)
model.eval()

# Evaluate on N=103
preds = []
t_eval = time.perf_counter()
with torch.no_grad():
    for i in range(0, len(X_test), 16):
        logits = model(X_test[i:i+16])
        preds.extend(logits.argmax(dim=1).numpy())
preds = np.array(preds)
print(f"Evaluated N=103 in {time.perf_counter()-t_eval:.2f}s")

# Single-image CPU latency (warmup 5 + 20 runs)
dummy = torch.randn(1, 3, 224, 224)
with torch.no_grad():
    for _ in range(5):
        _ = model(dummy)
    t_lat = time.perf_counter()
    for _ in range(20):
        _ = model(dummy)
    cpu_ms = ((time.perf_counter() - t_lat) / 20.0) * 1000.0

qwk = cohen_kappa_score(y_test, preds, weights="quadratic")
acc_5 = accuracy_score(y_test, preds)
bin_acc = accuracy_score((y_test >= 1).astype(int), (preds >= 1).astype(int))
y_ref_t = (y_test >= 2).astype(int)
y_ref_p = (preds >= 2).astype(int)
tp = int(((y_ref_t == 1) & (y_ref_p == 1)).sum())
fn = int(((y_ref_t == 1) & (y_ref_p == 0)).sum())
fp = int(((y_ref_t == 0) & (y_ref_p == 1)).sum())
tn = int(((y_ref_t == 0) & (y_ref_p == 0)).sum())
ref_sens = tp / max(1, tp + fn)
ref_spec = tn / max(1, tn + fp)
cm = confusion_matrix(y_test, preds, labels=[0,1,2,3,4])
total_params = sum(p.numel() for p in model.parameters())
disk_mb = os.path.getsize(ckpt_path) / (1024 * 1024)

res = {
    "model": "resnet152_saved",
    "total_params": total_params,
    "disk_mb": round(disk_mb, 2),
    "cpu_latency_ms": round(cpu_ms, 2),
    "qwk": round(float(qwk), 4),
    "overall_acc": round(float(acc_5) * 100, 2),
    "binary_screening_acc": round(float(bin_acc) * 100, 2),
    "referable_sensitivity": round(float(ref_sens) * 100, 2),
    "referable_specificity": round(float(ref_spec) * 100, 2),
    "triage_counts": {"TP": tp, "FN": fn, "FP": fp, "TN": tn},
    "confusion_matrix": cm.tolist()
}
with open("outputs/resnet150_metrics.json", "w") as f:
    json.dump(res, f, indent=2)

print(json.dumps(res, indent=2))
print("\nClassification Report:\n", classification_report(y_test, preds, labels=[0,1,2,3,4], zero_division=0))
