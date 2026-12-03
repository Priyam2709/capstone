import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

os.makedirs("documentation/figures", exist_ok=True)
plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#cbd5e1"
plt.rcParams["axes.linewidth"] = 1.0


def make_chart1_confusion_and_metrics():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.0, 4.6), dpi=300)
    fig.patch.set_facecolor("#ffffff")

    # Left: 5x5 Confusion Matrix
    cm = np.array([
        [22, 0,  7, 2, 3],
        [ 2, 0,  2, 1, 0],
        [ 6, 0, 13, 7, 6],
        [ 4, 0,  2, 6, 7],
        [ 1, 0,  1, 4, 7]
    ])
    labels = ["0-NoDR", "1-Mild", "2-Mod", "3-Sev", "4-PDR"]
    im = ax1.imshow(cm, cmap="YlGnBu", aspect="auto")

    ax1.set_xticks(np.arange(5))
    ax1.set_yticks(np.arange(5))
    ax1.set_xticklabels(labels, fontsize=9.5, fontweight="bold", color="#1e293b")
    ax1.set_yticklabels(labels, fontsize=9.5, fontweight="bold", color="#1e293b")
    ax1.set_xlabel("Predicted ICDR Stage", fontsize=10.5, fontweight="bold", color="#0f172a", labelpad=8)
    ax1.set_ylabel("Actual ICDR Stage (N=103)", fontsize=10.5, fontweight="bold", color="#0f172a", labelpad=8)
    ax1.set_title("MobileNetV2 Confusion Matrix (IDRiD N=103)", fontsize=11.5, fontweight="bold", color="#0f172a", pad=10)

    thresh = cm.max() * 0.55
    for i in range(5):
        for j in range(5):
            val = cm[i, j]
            color = "white" if val > thresh else "#0f172a"
            ax1.text(j, i, f"{val}", ha="center", va="center", color=color, fontsize=10.5, fontweight="bold")

    # Right: Stage-Wise Precision, Recall, F1-Score
    stages = ["Grade 0\nNo DR\n(N=34)", "Grade 1\nMild\n(N=5)", "Grade 2\nMod\n(N=32)", "Grade 3\nSevere\n(N=19)", "Grade 4\nPDR\n(N=13)"]
    precision = [62.86, 0.00, 52.00, 33.33, 30.43]
    recall    = [64.71, 0.00, 40.62, 31.58, 53.85]
    f1_pct    = [63.77, 0.00, 45.61, 32.43, 38.89]

    x = np.arange(len(stages))
    w = 0.25
    b1 = ax2.bar(x - w, precision, width=w, label="Precision (%)", color="#2563eb", edgecolor="none")
    b2 = ax2.bar(x,     recall,    width=w, label="Recall / Sens (%)", color="#0f766e", edgecolor="none")
    b3 = ax2.bar(x + w, f1_pct,    width=w, label="F1-Score (x100)", color="#d97706", edgecolor="none")

    ax2.set_xticks(x)
    ax2.set_xticklabels(stages, fontsize=8.8, fontweight="bold", color="#1e293b")
    ax2.set_ylim(0, 82)
    ax2.set_ylabel("Percentage / Score (%)", fontsize=10.5, fontweight="bold", color="#0f172a")
    ax2.set_title("Stage-Wise Diagnostic Metrics (QWK = 0.5823)", fontsize=11.5, fontweight="bold", color="#0f172a", pad=10)
    ax2.grid(axis="y", linestyle="--", alpha=0.4, color="#94a3b8")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=True, facecolor="#f8fafc", edgecolor="#e2e8f0", fontsize=8.5, loc="upper right")

    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            if h > 0:
                ax2.text(bar.get_x() + bar.get_width()/2, h + 1.2, f"{h:.0f}", ha="center", va="bottom", fontsize=7.5, color="#334155")

    plt.tight_layout(pad=1.8)
    plt.savefig("documentation/figures/chart1_confusion_and_metrics.png", dpi=300)
    plt.close()


def make_chart2_model_tradeoff():
    fig, ax = plt.subplots(figsize=(7.6, 4.8), dpi=300)
    fig.patch.set_facecolor("#ffffff")

    # Optimal Edge Zone Shading: Latency < 100 ms, Sensitivity >= 80%
    rect = patches.Rectangle((0, 80.0), 100, 11.5, linewidth=1.2, edgecolor="#059669", facecolor="#ecfdf5", alpha=0.85, zorder=1)
    ax.add_patch(rect)
    ax.text(50, 91.1, "OPTIMAL EDGE ZONE\n(CPU < 100ms & WHO >= 80%)", ha="center", va="top",
            fontsize=7.6, fontweight="bold", color="#047857", zorder=2)

    # Threshold lines
    ax.axhline(80.0, color="#dc2626", linestyle="--", linewidth=1.3, label="WHO Clinical Sensitivity Target (80%)", zorder=2)
    ax.axvline(50.0, color="#0f766e", linestyle=":", linewidth=1.4, label="Real-Time Edge Target (50 ms)", zorder=2)
    ax.axvline(100.0, color="#d97706", linestyle="--", linewidth=1.2, label="Max Acceptable CPU Latency (100 ms)", zorder=2)

    models = [
        ("MobileNetV2\n(Rajbardhan) [BEST SENS/SIZE]", 43.5, 85.94, 8.7, "#059669", (22, -14)),
        ("EfficientNet-B0\n(Likhith) [BEST QWK/SPEC]", 41.5, 84.38, 15.6, "#2563eb", (22, -52)),
        ("ResNet-50 (Ref)",                           145.0, 87.10, 98.0, "#64748b", (18, 10)),
        ("ResNet-152 Saved\n(Priyam)",                256.0, 54.69, 666.8, "#7c3aed", (20, 20)),
        ("VGG-16 (Ref)",                              420.0, 84.30, 528.0, "#94a3b8", (-70, -34)),
        ("ViT-B/16 (Ref)",                            510.0, 89.00, 330.0, "#475569", (-65, -34)),
    ]

    for name, lat, sens, size_mb, col, offset in models:
        bubble = max(90, min(650, size_mb * 1.1))
        edge = "#0f172a" if "BEST" in name else "white"
        lw = 2.0 if "BEST" in name else 1.2
        ax.scatter(lat, sens, s=bubble, color=col, alpha=0.88, edgecolors=edge, linewidth=lw, zorder=4)
        ax.annotate(f"{name}\n({lat:.1f}ms, {sens:.1f}%, {size_mb:.1f}MB)",
                    xy=(lat, sens), xytext=offset, textcoords="offset points",
                    fontsize=7.6, fontweight="bold" if "BEST" in name else "normal",
                    color="#065f46" if "MobileNet" in name else ("#1d4ed8" if "EfficientNet" in name else "#1e293b"),
                    arrowprops=dict(arrowstyle="-", color="#94a3b8", lw=0.8), zorder=5)

    ax.set_xlim(-10, 575)
    ax.set_ylim(50.0, 92.5)
    ax.set_xlabel("CPU Inference Latency (ms)  [Lower is Faster]", fontsize=10.5, fontweight="bold", color="#0f172a")
    ax.set_ylabel("Referable DR Sensitivity (%)  [Higher is Better]", fontsize=10.5, fontweight="bold", color="#0f172a")
    ax.set_title("Model Trade-Off: Latency vs. Sensitivity (Bubble = Model Size MB)", fontsize=11.5, fontweight="bold", color="#0f172a", pad=10)
    ax.grid(True, linestyle="--", alpha=0.35, color="#cbd5e1")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="lower right", fontsize=8.0, frameon=True, facecolor="#ffffff", edgecolor="#cbd5e1")

    plt.tight_layout()
    plt.savefig("documentation/figures/chart2_model_tradeoff.png", dpi=300)
    plt.close()


def make_chart3_latency_size_bars():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 3.8), dpi=300)
    fig.patch.set_facecolor("#ffffff")

    names = ["EfficientNet-B0\n(Likhith)", "MobileNetV2\n(Rajbardhan)", "ResNet-50\n(Ref)", "ResNet-152 Saved\n(Priyam)", "VGG-16\n(Ref)", "ViT-B/16\n(Ref)"]
    latencies = [41.5, 43.5, 145.0, 256.0, 420.0, 510.0]
    sizes_mb  = [15.6, 8.7,  98.0,  666.8, 528.0, 330.0]
    colors    = ["#2563eb", "#059669", "#64748b", "#7c3aed", "#94a3b8", "#475569"]

    y = np.arange(len(names))
    ax1.barh(y, latencies, color=colors, height=0.6)
    ax1.axvline(50, color="#0f766e", linestyle=":", linewidth=1.4, label="50 ms Real-Time Edge")
    ax1.axvline(100, color="#dc2626", linestyle="--", linewidth=1.2, label="100 ms Limit")
    ax1.set_yticks(y)
    ax1.set_yticklabels(names, fontsize=8.8, fontweight="bold", color="#1e293b")
    ax1.invert_yaxis()
    ax1.set_xlim(0, 590)
    ax1.set_xlabel("CPU Latency (ms)", fontsize=10, fontweight="bold", color="#0f172a")
    ax1.set_title("Edge CPU Inference Latency (Lower is Better)", fontsize=11, fontweight="bold", color="#0f172a")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="upper right", fontsize=8)
    for i, v in enumerate(latencies):
        ax1.text(v + 8, i, f"{v:.1f} ms", va="center", fontsize=8.5, fontweight="bold" if i in (0, 1) else "normal", color="#065f46" if i == 1 else ("#1d4ed8" if i == 0 else "#334155"))

    ax2.barh(y, sizes_mb, color=colors, height=0.6)
    ax2.set_yticks(y)
    ax2.set_yticklabels([""] * len(names))
    ax2.invert_yaxis()
    ax2.set_xlim(0, 760)
    ax2.set_xlabel("Model Disk Size (MB)", fontsize=10, fontweight="bold", color="#0f172a")
    ax2.set_title("Storage Footprint Comparison (Lower is Better)", fontsize=11, fontweight="bold", color="#0f172a")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for i, v in enumerate(sizes_mb):
        ax2.text(v + 8, i, f"{v:.1f} MB", va="center", fontsize=8.5, fontweight="bold" if i == 0 else "normal", color="#065f46" if i == 0 else "#334155")

    plt.tight_layout(pad=1.5)
    plt.savefig("documentation/figures/chart3_latency_size_bars.png", dpi=300)
    plt.close()


if __name__ == "__main__":
    make_chart1_confusion_and_metrics()
    make_chart2_model_tradeoff()
    make_chart3_latency_size_bars()
    print("[SUCCESS] Generated 3 benchmark charts in documentation/figures/")
