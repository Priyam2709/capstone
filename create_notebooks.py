import json
import os

def md_cell(text):
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in text.strip().split("\n")]
    }

def code_cell(code):
    lines = code.strip().split("\n")
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + "\n" for line in lines[:-1]] + ([lines[-1]] if lines else [])
    }

def build_notebook(cells):
    return {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "name": "python",
                "version": "3.10.0"
            },
            "accelerator": "GPU"
        },
        "cells": cells
    }

COMMON_PREPROCESS_CODE = '''
import os
import json
import time
import random
import numpy as np
import pandas as pd
import cv2
from PIL import Image
import matplotlib.pyplot as plt
import seaborn as sns

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader, WeightedRandomSampler
from torchvision import models, transforms
from sklearn.model_selection import StratifiedShuffleSplit
from sklearn.metrics import (
    accuracy_score, classification_report, confusion_matrix, cohen_kappa_score
)

def seed_everything(seed=42):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)

seed_everything(42)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
os.makedirs("outputs", exist_ok=True)
print("Using device:", device)
'''

COMMON_DATASET_CODE = '''
# Configure dataset paths (works with cloned GitHub repo or Google Drive IDRiD folder)
# If running in Google Colab with Drive, uncomment:
# from google.colab import drive
# drive.mount('/content/drive')

DATA_ROOT = "."  # Change to your IDRiD root path if stored in Google Drive
TRAIN_CSV = os.path.join(DATA_ROOT, "data/labels/idrid_disease_grading_train.csv")
TEST_CSV  = os.path.join(DATA_ROOT, "data/labels/idrid_disease_grading_test.csv")

assert os.path.exists(TRAIN_CSV), f"Missing {TRAIN_CSV}. Clone repo or set DATA_ROOT."
assert os.path.exists(TEST_CSV), f"Missing {TEST_CSV}. Clone repo or set DATA_ROOT."

train_full_df = pd.read_csv(TRAIN_CSV)
test_df = pd.read_csv(TEST_CSV)
print(f"Loaded IDRiD Train: {len(train_full_df)} | Official Test (N=103): {len(test_df)}")
print("Train class counts:\\n", train_full_df["retinopathy_grade"].value_counts().sort_index())
print("Test class counts:\\n", test_df["retinopathy_grade"].value_counts().sort_index())

# Stratified 85/15 Train/Val Split on the 413 training images
sss = StratifiedShuffleSplit(n_splits=1, test_size=0.15, random_state=42)
train_idx, val_idx = next(sss.split(train_full_df, train_full_df["retinopathy_grade"]))
train_df = train_full_df.iloc[train_idx].reset_index(drop=True)
val_df   = train_full_df.iloc[val_idx].reset_index(drop=True)
print(f"Split -> Train: {len(train_df)}, Val: {len(val_df)}, Test: {len(test_df)}")
'''

COMMON_CLAHE_DATASET = '''
def apply_circular_crop_and_clahe(img_bgr, clip_limit=2.0, grid_size=(8, 8), use_clahe=True):
    # Circular fundus mask crop (removes black borders)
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
        img_rgb = cv2.cvtColor(lab_eq, cv2.COLOR_LAB2RGB)
    else:
        img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    return Image.fromarray(img_rgb)

class IDRiDDataset(Dataset):
    def __init__(self, df, data_root=".", transform=None, use_clahe=True):
        self.df = df.reset_index(drop=True)
        self.data_root = data_root
        self.transform = transform
        self.use_clahe = use_clahe

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        rel_path = row["image_path"]
        img_path = os.path.join(self.data_root, rel_path)
        img_bgr = cv2.imread(img_path)
        if img_bgr is None:
            raise FileNotFoundError(f"Could not read image: {img_path}")
        pil_img = apply_circular_crop_and_clahe(img_bgr, use_clahe=self.use_clahe)
        if self.transform:
            tensor_img = self.transform(pil_img)
        else:
            tensor_img = transforms.ToTensor()(pil_img)
        label = int(row["retinopathy_grade"])
        return tensor_img, label

train_tfms = transforms.Compose([
    transforms.RandomHorizontalFlip(p=0.5),
    transforms.RandomVerticalFlip(p=0.5),
    transforms.RandomRotation(degrees=20),
    transforms.ColorJitter(brightness=0.1, contrast=0.1),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

eval_tfms = transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

train_ds = IDRiDDataset(train_df, DATA_ROOT, transform=train_tfms, use_clahe=True)
val_ds   = IDRiDDataset(val_df,   DATA_ROOT, transform=eval_tfms,  use_clahe=True)
test_ds  = IDRiDDataset(test_df,  DATA_ROOT, transform=eval_tfms,  use_clahe=True)

train_loader = DataLoader(train_ds, batch_size=16, shuffle=True,  num_workers=2, pin_memory=True)
val_loader   = DataLoader(val_ds,   batch_size=16, shuffle=False, num_workers=2, pin_memory=True)
test_loader  = DataLoader(test_ds,  batch_size=16, shuffle=False, num_workers=2, pin_memory=True)

# Inverse-frequency class weights matching MobileNetV2 benchmark
class_counts = train_df["retinopathy_grade"].value_counts().sort_index().values
inv_weights = len(train_df) / (5.0 * class_counts)
class_weights_tensor = torch.tensor(inv_weights, dtype=torch.float32).to(device)
print("Inverse-frequency class weights:", np.round(inv_weights, 2))
'''

COMMON_TRAIN_EVAL = '''
def train_and_evaluate(model, model_tag, epochs=15, lr=1e-4, use_class_weights=True):
    criterion = nn.CrossEntropyLoss(weight=class_weights_tensor if use_class_weights else None)
    optimizer = torch.optim.AdamW(filter(lambda p: p.requires_grad, model.parameters()), lr=lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs, eta_min=1e-6)

    best_qwk = -1.0
    best_ckpt = f"outputs/{model_tag}_best.pth"
    history = {"train_loss": [], "val_loss": [], "val_qwk": [], "val_acc": []}

    for epoch in range(1, epochs + 1):
        model.train()
        tr_loss = 0.0
        for x, y in train_loader:
            x, y = x.to(device), y.to(device)
            optimizer.zero_grad()
            logits = model(x)
            loss = criterion(logits, y)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
            tr_loss += loss.item() * x.size(0)
        scheduler.step()
        tr_loss /= len(train_loader.dataset)

        # Validation
        model.eval()
        val_loss = 0.0
        val_preds, val_targets = [], []
        with torch.no_grad():
            for x, y in val_loader:
                x, y = x.to(device), y.to(device)
                logits = model(x)
                loss = criterion(logits, y)
                val_loss += loss.item() * x.size(0)
                val_preds.extend(logits.argmax(dim=1).cpu().numpy())
                val_targets.extend(y.cpu().numpy())
        val_loss /= len(val_loader.dataset)
        val_qwk = cohen_kappa_score(val_targets, val_preds, weights="quadratic")
        val_acc = accuracy_score(val_targets, val_preds)

        history["train_loss"].append(tr_loss)
        history["val_loss"].append(val_loss)
        history["val_qwk"].append(val_qwk)
        history["val_acc"].append(val_acc)

        if val_qwk > best_qwk:
            best_qwk = val_qwk
            torch.save(model.state_dict(), best_ckpt)

        print(f"Epoch {epoch:02d}/{epochs} | Train Loss: {tr_loss:.4f} | Val Loss: {val_loss:.4f} | Val QWK: {val_qwk:.4f} | Val Acc: {val_acc*100:.2f}%")

    # Official Hold-Out Test Set Evaluation (N=103)
    model.load_state_dict(torch.load(best_ckpt, map_location=device))
    model.eval()
    test_preds, test_targets = [], []
    with torch.no_grad():
        for x, y in test_loader:
            x = x.to(device)
            logits = model(x)
            test_preds.extend(logits.argmax(dim=1).cpu().numpy())
            test_targets.extend(y.numpy())

    test_preds = np.array(test_preds)
    test_targets = np.array(test_targets)

    qwk = cohen_kappa_score(test_targets, test_preds, weights="quadratic")
    acc_5class = accuracy_score(test_targets, test_preds)

    # Hierarchical Triage Metrics
    # Level 1: Any DR (1-4) vs No DR (0)
    y_bin_true = (test_targets >= 1).astype(int)
    y_bin_pred = (test_preds >= 1).astype(int)
    bin_acc = accuracy_score(y_bin_true, y_bin_pred)

    # Level 2: Referable DR (2,3,4) vs Non-Referable (0,1)
    y_ref_true = (test_targets >= 2).astype(int)
    y_ref_pred = (test_preds >= 2).astype(int)
    tp = int(((y_ref_true == 1) & (y_ref_pred == 1)).sum())
    fn = int(((y_ref_true == 1) & (y_ref_pred == 0)).sum())
    fp = int(((y_ref_true == 0) & (y_ref_pred == 1)).sum())
    tn = int(((y_ref_true == 0) & (y_ref_pred == 0)).sum())
    ref_sens = tp / max(1, tp + fn)
    ref_spec = tn / max(1, tn + fp)

    # CPU Latency Benchmark (50 single-image passes after warmup)
    model_cpu = model.to("cpu").eval()
    dummy_in = torch.randn(1, 3, 224, 224)
    with torch.no_grad():
        for _ in range(10):
            _ = model_cpu(dummy_in)
        t0 = time.perf_counter()
        for _ in range(50):
            _ = model_cpu(dummy_in)
        cpu_ms = ((time.perf_counter() - t0) / 50.0) * 1000.0
    model.to(device)

    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    disk_mb = os.path.getsize(best_ckpt) / (1024 * 1024)

    cm = confusion_matrix(test_targets, test_preds, labels=[0, 1, 2, 3, 4])
    report = classification_report(test_targets, test_preds, labels=[0, 1, 2, 3, 4], output_dict=True, zero_division=0)

    metrics = {
        "model": model_tag,
        "total_params": total_params,
        "trainable_params": trainable_params,
        "disk_mb": round(disk_mb, 2),
        "cpu_latency_ms": round(cpu_ms, 2),
        "qwk": round(float(qwk), 4),
        "overall_acc": round(float(acc_5class) * 100, 2),
        "binary_screening_acc": round(float(bin_acc) * 100, 2),
        "referable_sensitivity": round(float(ref_sens) * 100, 2),
        "referable_specificity": round(float(ref_spec) * 100, 2),
        "triage_counts": {"TP": tp, "FN": fn, "FP": fp, "TN": tn},
        "confusion_matrix": cm.tolist(),
        "classification_report": report
    }
    with open(f"outputs/{model_tag}_metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)

    print("\\n" + "="*60)
    print(f"OFFICIAL IDRiD TEST RESULTS (N={len(test_targets)}) - {model_tag.upper()}")
    print("="*60)
    print(f"QWK (kappa_w)           : {qwk:.4f}")
    print(f"Referable Sensitivity   : {ref_sens*100:.2f}% (WHO >= 80%)")
    print(f"Referable Specificity   : {ref_spec*100:.2f}%")
    print(f"Binary Screening Acc    : {bin_acc*100:.2f}%")
    print(f"Overall 5-Class Acc     : {acc_5class*100:.2f}%")
    print(f"CPU Inference Latency   : {cpu_ms:.2f} ms")
    print(f"Disk Size (.pth)        : {disk_mb:.2f} MB | Params: {total_params:,}")
    print("\\nClassification Report:\\n", classification_report(test_targets, test_preds, labels=[0,1,2,3,4], zero_division=0))
    return metrics, history, cm
'''

GRADCAM_PLOT_CODE = '''
# Plot Confusion Matrix & Training History
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))
sns.heatmap(cm, annot=True, fmt="d", cmap="YlGnBu", ax=ax1,
            xticklabels=["0-NoDR","1-Mild","2-Mod","3-Sev","4-PDR"],
            yticklabels=["0-NoDR","1-Mild","2-Mod","3-Sev","4-PDR"])
ax1.set_title(f"{MODEL_TAG} Confusion Matrix (N=103)")
ax1.set_xlabel("Predicted")
ax1.set_ylabel("Actual")

ax2.plot(history["train_loss"], label="Train Loss")
ax2.plot(history["val_loss"], label="Val Loss")
ax2.set_title(f"{MODEL_TAG} Loss Convergence")
ax2.set_xlabel("Epoch")
ax2.legend()
plt.tight_layout()
plt.savefig(f"outputs/{MODEL_TAG}_summary.png", dpi=200)
plt.show()
'''

# 1. EfficientNet-B0 Notebook
eff_cells = [
    md_cell("""# DRISHTI-AI: EfficientNet-B0 Benchmark on Official IDRiD Track B (N=103)
**Owner:** Kadambala Likhith (12314034) — Machine Learning 3  
**Purpose:** Train & evaluate **EfficientNet-B0** under the exact same CIELAB Rayleigh CLAHE preprocessing, inverse-frequency weighted cross-entropy, AdamW + Cosine Annealing (15 epochs), and $N=103$ test protocol as MobileNetV2 for the Multi-Model Comparative Benchmark Paper."""),
    code_cell(COMMON_PREPROCESS_CODE),
    code_cell(COMMON_DATASET_CODE),
    code_cell(COMMON_CLAHE_DATASET),
    code_cell("""
MODEL_TAG = "efficientnet_b0"
effnet = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)

# Freeze early MBConv stages (features[:5]), fine-tune top MBConv stages (features[5:]) + classifier
for param in effnet.features[:5].parameters():
    param.requires_grad = False

in_features = effnet.classifier[1].in_features
effnet.classifier = nn.Sequential(
    nn.Dropout(p=0.40),
    nn.Linear(in_features, 5)
)
effnet = effnet.to(device)

total_p = sum(p.numel() for p in effnet.parameters())
train_p = sum(p.numel() for p in effnet.parameters() if p.requires_grad)
print(f"EfficientNet-B0 -> Total Params: {total_p:,} | Trainable: {train_p:,} | Frozen: {total_p - train_p:,}")
"""),
    code_cell(COMMON_TRAIN_EVAL),
    code_cell("""
metrics, history, cm = train_and_evaluate(effnet, MODEL_TAG, epochs=15, lr=1e-4, use_class_weights=True)
"""),
    code_cell(GRADCAM_PLOT_CODE),
    code_cell("""
# Grad-CAM on EfficientNet-B0 final convolutional block: model.features[-1]
target_layer = effnet.features[-1]
activations, gradients = [], []

def fwd_hook(m, inp, out):
    activations.append(out.detach())

def bwd_hook(m, grad_in, grad_out):
    gradients.append(grad_out[0].detach())

h1 = target_layer.register_forward_hook(fwd_hook)
h2 = target_layer.register_full_backward_hook(bwd_hook)

sample_img, sample_lbl = test_ds[0]
inp = sample_img.unsqueeze(0).to(device)
effnet.zero_grad()
out = effnet(inp)
pred_cls = out.argmax(dim=1).item()
out[0, pred_cls].backward()

weights = gradients[0].mean(dim=(2, 3), keepdim=True)
cam = F.relu((weights * activations[0]).sum(dim=1, keepdim=True))
cam = F.interpolate(cam, size=(224, 224), mode="bilinear", align_corners=False).squeeze().cpu().numpy()
cam = (cam - cam.min()) / (cam.max() - cam.min() + 1e-8)

h1.remove()
h2.remove()

plt.figure(figsize=(5, 5))
plt.imshow(np.clip(sample_img.permute(1,2,0).numpy()*0.229 + 0.485, 0, 1))
plt.imshow(cam, cmap="jet", alpha=0.45)
plt.title(f"EfficientNet-B0 Grad-CAM | Actual: {sample_lbl}, Pred: {pred_cls}")
plt.axis("off")
plt.savefig("outputs/efficientnet_b0_gradcam.png", dpi=200)
plt.show()
""")
]

# 2. ResNet-150 / ResNet-152 Notebook
res_cells = [
    md_cell("""# DRISHTI-AI: ResNet-150 / ResNet-152 Benchmark on Official IDRiD Track B (N=103)
**Owner:** Priyam Saxena (12313674) — Machine Learning 2  
**Purpose:** Train & evaluate **ResNet-152 (ResNet-150 family)** under the exact same CIELAB Rayleigh CLAHE preprocessing, inverse-frequency weighted cross-entropy, AdamW + Cosine Annealing (15 epochs), and $N=103$ test protocol as MobileNetV2 for the Multi-Model Comparative Benchmark Paper."""),
    code_cell(COMMON_PREPROCESS_CODE),
    code_cell(COMMON_DATASET_CODE),
    code_cell(COMMON_CLAHE_DATASET),
    code_cell("""
MODEL_TAG = "resnet150"
resnet = models.resnet152(weights=models.ResNet152_Weights.DEFAULT)

# Freeze early residual stages (conv1, bn1, layer1, layer2, layer3); fine-tune layer4 + fc
for name, param in resnet.named_parameters():
    if not (name.startswith("layer4") or name.startswith("fc")):
        param.requires_grad = False

in_features = resnet.fc.in_features
resnet.fc = nn.Sequential(
    nn.Dropout(p=0.40),
    nn.Linear(in_features, 5)
)
resnet = resnet.to(device)

total_p = sum(p.numel() for p in resnet.parameters())
train_p = sum(p.numel() for p in resnet.parameters() if p.requires_grad)
print(f"ResNet-152 (ResNet-150) -> Total Params: {total_p:,} | Trainable: {train_p:,} | Frozen: {total_p - train_p:,}")
"""),
    code_cell(COMMON_TRAIN_EVAL),
    code_cell("""
metrics, history, cm = train_and_evaluate(resnet, MODEL_TAG, epochs=15, lr=1e-4, use_class_weights=True)
"""),
    code_cell(GRADCAM_PLOT_CODE),
    code_cell("""
# Grad-CAM on ResNet-152 final residual bottleneck block: model.layer4[-1]
target_layer = resnet.layer4[-1]
activations, gradients = [], []

def fwd_hook(m, inp, out):
    activations.append(out.detach())

def bwd_hook(m, grad_in, grad_out):
    gradients.append(grad_out[0].detach())

h1 = target_layer.register_forward_hook(fwd_hook)
h2 = target_layer.register_full_backward_hook(bwd_hook)

sample_img, sample_lbl = test_ds[0]
inp = sample_img.unsqueeze(0).to(device)
resnet.zero_grad()
out = resnet(inp)
pred_cls = out.argmax(dim=1).item()
out[0, pred_cls].backward()

weights = gradients[0].mean(dim=(2, 3), keepdim=True)
cam = F.relu((weights * activations[0]).sum(dim=1, keepdim=True))
cam = F.interpolate(cam, size=(224, 224), mode="bilinear", align_corners=False).squeeze().cpu().numpy()
cam = (cam - cam.min()) / (cam.max() - cam.min() + 1e-8)

h1.remove()
h2.remove()

plt.figure(figsize=(5, 5))
plt.imshow(np.clip(sample_img.permute(1,2,0).numpy()*0.229 + 0.485, 0, 1))
plt.imshow(cam, cmap="jet", alpha=0.45)
plt.title(f"ResNet-150/152 Grad-CAM | Actual: {sample_lbl}, Pred: {pred_cls}")
plt.axis("off")
plt.savefig("outputs/resnet150_gradcam.png", dpi=200)
plt.show()
""")
]

# 3. Ablation Study & Multi-Model Comparative Paper Notebook
ablation_cells = [
    md_cell("""# DRISHTI-AI: Ablation Study & Multi-Model Comparative Paper Aggregator
**Purpose:**
1. Run the **2-Row MobileNetV2 Ablation Study** on IDRiD Track B ($N=103$):
   - **Ablation A:** Raw RGB (no CLAHE) + Weighted Cross-Entropy
   - **Ablation B:** CIELAB Rayleigh CLAHE + Unweighted Cross-Entropy
2. Aggregate `outputs/efficientnet_b0_metrics.json`, `outputs/resnet150_metrics.json`, and the verified `MobileNetV2` baseline (`QWK=0.5823, Sens=85.94%, Spec=71.79%, CPU=43.47ms`) into a publication-ready **Comparison Table** & **LaTeX code**."""),
    code_cell(COMMON_PREPROCESS_CODE),
    code_cell(COMMON_DATASET_CODE),
    code_cell(COMMON_CLAHE_DATASET),
    code_cell(COMMON_TRAIN_EVAL),
    code_cell("""
def build_mobilenet_v2():
    m = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.DEFAULT)
    for p in m.features[:14].parameters():
        p.requires_grad = False
    m.classifier = nn.Sequential(nn.Dropout(0.40), nn.Linear(m.last_channel, 5))
    return m.to(device)

# Ablation A: Raw RGB (use_clahe=False) + Weighted Loss
train_ds_raw = IDRiDDataset(train_df, DATA_ROOT, transform=train_tfms, use_clahe=False)
val_ds_raw   = IDRiDDataset(val_df,   DATA_ROOT, transform=eval_tfms,  use_clahe=False)
test_ds_raw  = IDRiDDataset(test_df,  DATA_ROOT, transform=eval_tfms,  use_clahe=False)

train_loader = DataLoader(train_ds_raw, batch_size=16, shuffle=True,  num_workers=2, pin_memory=True)
val_loader   = DataLoader(val_ds_raw,   batch_size=16, shuffle=False, num_workers=2, pin_memory=True)
test_loader  = DataLoader(test_ds_raw,  batch_size=16, shuffle=False, num_workers=2, pin_memory=True)

m_raw = build_mobilenet_v2()
ablation_raw, _, _ = train_and_evaluate(m_raw, "mobilenetv2_ablation_raw_rgb", epochs=15, lr=1e-4, use_class_weights=True)
"""),
    code_cell("""
# Ablation B: CIELAB CLAHE (use_clahe=True) + Unweighted Cross-Entropy
train_loader = DataLoader(train_ds, batch_size=16, shuffle=True,  num_workers=2, pin_memory=True)
val_loader   = DataLoader(val_ds,   batch_size=16, shuffle=False, num_workers=2, pin_memory=True)
test_loader  = DataLoader(test_ds,  batch_size=16, shuffle=False, num_workers=2, pin_memory=True)

m_unw = build_mobilenet_v2()
ablation_unw, _, _ = train_and_evaluate(m_unw, "mobilenetv2_ablation_unweighted", epochs=15, lr=1e-4, use_class_weights=False)
"""),
    code_cell("""
# Aggregate all models into a Comparative Research Paper Table & LaTeX output
baseline_mobilenet = {
    "model": "MobileNetV2 (Full Pipeline)",
    "total_params": 2230277,
    "disk_mb": 8.7,
    "cpu_latency_ms": 43.47,
    "qwk": 0.5823,
    "referable_sensitivity": 85.94,
    "referable_specificity": 71.79,
    "overall_acc": 46.60
}

rows = [baseline_mobilenet, ablation_raw, ablation_unw]
for tag in ["efficientnet_b0", "resnet150"]:
    jpath = f"outputs/{tag}_metrics.json"
    if os.path.exists(jpath):
        with open(jpath) as f:
            rows.append(json.load(f))
    else:
        print(f"[INFO] {jpath} not found yet. Run DRISHTI_AI_{tag}.ipynb first.")

comp_df = pd.DataFrame(rows)[["model", "total_params", "disk_mb", "cpu_latency_ms", "qwk", "referable_sensitivity", "referable_specificity", "overall_acc"]]
print("\\n=== MULTI-MODEL & ABLATION COMPARISON (IDRiD N=103) ===")
display(comp_df)
comp_df.to_csv("outputs/comparative_paper_results.csv", index=False)
print("\\nLaTeX Table:\\n")
print(comp_df.to_latex(index=False, float_format="%.2f"))
""")
]

notebooks = {
    "DRISHTI_AI_EfficientNetB0.ipynb": eff_cells,
    "DRISHTI_AI_ResNet150.ipynb": res_cells,
    "DRISHTI_AI_Ablation_and_Comparison.ipynb": ablation_cells,
}

for fname, cells in notebooks.items():
    nb = build_notebook(cells)
    with open(fname, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2)
    print(f"[SUCCESS] Created {fname} ({len(cells)} cells)")
