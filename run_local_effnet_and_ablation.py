import os
import time
import json
import random
import numpy as np
import pandas as pd
import cv2
import torch
import torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader
from torchvision import models, transforms
from sklearn.model_selection import StratifiedShuffleSplit
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, cohen_kappa_score

def seed_everything(seed=42):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)

seed_everything(42)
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

norm_tfm = transforms.Compose([
    transforms.ToPILImage(),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

train_full_df = pd.read_csv("data/labels/idrid_disease_grading_train.csv")
test_df = pd.read_csv("data/labels/idrid_disease_grading_test.csv")

sss = StratifiedShuffleSplit(n_splits=1, test_size=0.15, random_state=42)
train_idx, val_idx = next(sss.split(train_full_df, train_full_df["retinopathy_grade"]))
train_df = train_full_df.iloc[train_idx].reset_index(drop=True)
val_df   = train_full_df.iloc[val_idx].reset_index(drop=True)

def load_split_tensors(df, use_clahe=True):
    xs, ys = [], []
    for _, row in df.iterrows():
        bgr = cv2.imread(row["image_path"])
        rgb = apply_circular_crop_and_clahe(bgr, use_clahe=use_clahe)
        xs.append(norm_tfm(rgb))
        ys.append(int(row["retinopathy_grade"]))
    return torch.stack(xs), torch.tensor(ys, dtype=torch.long)

cache_clahe = "outputs/idrid_cache_clahe.pt"
cache_raw   = "outputs/idrid_cache_raw.pt"

if not os.path.exists(cache_clahe):
    t0 = time.perf_counter()
    print("[CACHE] Building CLAHE tensor cache...")
    X_tr_c, y_tr_c = load_split_tensors(train_df, use_clahe=True)
    X_va_c, y_va_c = load_split_tensors(val_df,   use_clahe=True)
    X_te_c, y_te_c = load_split_tensors(test_df,  use_clahe=True)
    torch.save((X_tr_c, y_tr_c, X_va_c, y_va_c, X_te_c, y_te_c), cache_clahe)
    print(f"[CACHE] Saved {cache_clahe} in {time.perf_counter()-t0:.1f}s")
else:
    X_tr_c, y_tr_c, X_va_c, y_va_c, X_te_c, y_te_c = torch.load(cache_clahe)

if not os.path.exists(cache_raw):
    t0 = time.perf_counter()
    print("[CACHE] Building Raw RGB tensor cache...")
    X_tr_r, y_tr_r = load_split_tensors(train_df, use_clahe=False)
    X_va_r, y_va_r = load_split_tensors(val_df,   use_clahe=False)
    X_te_r, y_te_r = load_split_tensors(test_df,  use_clahe=False)
    torch.save((X_tr_r, y_tr_r, X_va_r, y_va_r, X_te_r, y_te_r), cache_raw)
    print(f"[CACHE] Saved {cache_raw} in {time.perf_counter()-t0:.1f}s")
else:
    X_tr_r, y_tr_r, X_va_r, y_va_r, X_te_r, y_te_r = torch.load(cache_raw)

class_counts = np.bincount(y_tr_c.numpy(), minlength=5)
inv_weights = len(y_tr_c) / (5.0 * class_counts)
class_weights_tensor = torch.tensor(inv_weights, dtype=torch.float32)
print("Inverse-frequency weights:", np.round(inv_weights, 2))

def train_and_eval(model, model_tag, X_tr, y_tr, X_va, y_va, X_te, y_te, epochs=15, lr=1e-4, use_weights=True):
    tr_loader = DataLoader(TensorDataset(X_tr, y_tr), batch_size=16, shuffle=True)
    va_loader = DataLoader(TensorDataset(X_va, y_va), batch_size=16, shuffle=False)
    te_loader = DataLoader(TensorDataset(X_te, y_te), batch_size=16, shuffle=False)

    criterion = nn.CrossEntropyLoss(weight=class_weights_tensor if use_weights else None)
    optimizer = torch.optim.AdamW(filter(lambda p: p.requires_grad, model.parameters()), lr=lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs, eta_min=1e-6)

    best_qwk = -999.0
    ckpt_path = f"outputs/{model_tag}_best.pth"
    t_start = time.perf_counter()

    for ep in range(1, epochs + 1):
        model.train()
        tr_loss = 0.0
        for xb, yb in tr_loader:
            optimizer.zero_grad()
            logits = model(xb)
            loss = criterion(logits, yb)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            tr_loss += loss.item() * xb.size(0)
        scheduler.step()
        tr_loss /= len(X_tr)

        model.eval()
        va_preds = []
        with torch.no_grad():
            for xb, _ in va_loader:
                va_preds.extend(model(xb).argmax(dim=1).numpy())
        va_qwk = cohen_kappa_score(y_va.numpy(), va_preds, weights="quadratic")
        if va_qwk > best_qwk:
            best_qwk = va_qwk
            torch.save(model.state_dict(), ckpt_path)
        if ep in (1, 5, 10, 15):
            print(f"[{model_tag}] Ep {ep:02d}/{epochs} | Train Loss: {tr_loss:.4f} | Val QWK: {va_qwk:.4f} | Elapsed: {time.perf_counter()-t_start:.1f}s")

    # Test Evaluation
    model.load_state_dict(torch.load(ckpt_path, map_location="cpu"))
    model.eval()
    preds = []
    with torch.no_grad():
        for xb, _ in te_loader:
            preds.extend(model(xb).argmax(dim=1).numpy())
    preds = np.array(preds)
    yt = y_te.numpy()

    # CPU Latency
    dummy = torch.randn(1, 3, 224, 224)
    with torch.no_grad():
        for _ in range(5):
            _ = model(dummy)
        t_lat = time.perf_counter()
        for _ in range(25):
            _ = model(dummy)
        cpu_ms = ((time.perf_counter() - t_lat) / 25.0) * 1000.0

    qwk = cohen_kappa_score(yt, preds, weights="quadratic")
    acc5 = accuracy_score(yt, preds)
    bin_acc = accuracy_score((yt >= 1).astype(int), (preds >= 1).astype(int))
    y_rt = (yt >= 2).astype(int)
    y_rp = (preds >= 2).astype(int)
    tp = int(((y_rt == 1) & (y_rp == 1)).sum())
    fn = int(((y_rt == 1) & (y_rp == 0)).sum())
    fp = int(((y_rt == 0) & (y_rp == 1)).sum())
    tn = int(((y_rt == 0) & (y_rp == 0)).sum())
    sens = tp / max(1, tp + fn)
    spec = tn / max(1, tn + fp)
    cm = confusion_matrix(yt, preds, labels=[0,1,2,3,4])

    metrics = {
        "model": model_tag,
        "total_params": sum(p.numel() for p in model.parameters()),
        "trainable_params": sum(p.numel() for p in model.parameters() if p.requires_grad),
        "disk_mb": round(os.path.getsize(ckpt_path) / (1024 * 1024), 2),
        "cpu_latency_ms": round(cpu_ms, 2),
        "qwk": round(float(qwk), 4),
        "overall_acc": round(float(acc5) * 100, 2),
        "binary_screening_acc": round(float(bin_acc) * 100, 2),
        "referable_sensitivity": round(float(sens) * 100, 2),
        "referable_specificity": round(float(spec) * 100, 2),
        "triage_counts": {"TP": tp, "FN": fn, "FP": fp, "TN": tn},
        "confusion_matrix": cm.tolist()
    }
    with open(f"outputs/{model_tag}_metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)
    print(f"=== {model_tag} DONE === QWK={qwk:.4f} | Sens={sens*100:.2f}% | Spec={spec*100:.2f}% | Acc={acc5*100:.2f}% | CPU={cpu_ms:.2f}ms")
    return metrics

# 1. EfficientNet-B0
seed_everything(42)
eff = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
for p in eff.features[:5].parameters():
    p.requires_grad = False
eff.classifier = nn.Sequential(nn.Dropout(0.40), nn.Linear(eff.classifier[1].in_features, 5))
train_and_eval(eff, "efficientnet_b0", X_tr_c, y_tr_c, X_va_c, y_va_c, X_te_c, y_te_c, epochs=15, lr=1e-4, use_weights=True)

# 2. MobileNetV2 Ablation A: Raw RGB + Weighted Loss
seed_everything(42)
m_raw = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.DEFAULT)
for p in m_raw.features[:14].parameters():
    p.requires_grad = False
m_raw.classifier = nn.Sequential(nn.Dropout(0.40), nn.Linear(m_raw.last_channel, 5))
train_and_eval(m_raw, "mobilenetv2_ablation_raw_rgb", X_tr_r, y_tr_r, X_va_r, y_va_r, X_te_r, y_te_r, epochs=15, lr=1e-4, use_weights=True)

# 3. MobileNetV2 Ablation B: CIELAB CLAHE + Unweighted Loss
seed_everything(42)
m_unw = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.DEFAULT)
for p in m_unw.features[:14].parameters():
    p.requires_grad = False
m_unw.classifier = nn.Sequential(nn.Dropout(0.40), nn.Linear(m_unw.last_channel, 5))
train_and_eval(m_unw, "mobilenetv2_ablation_unweighted", X_tr_c, y_tr_c, X_va_c, y_va_c, X_te_c, y_te_c, epochs=15, lr=1e-4, use_weights=False)

print("[ALL LOCAL BENCHMARKS COMPLETE]")
