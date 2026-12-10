"""
Generate all paper/report figures from the measured experiment artefacts.
Print-friendly (300 dpi, light theme) — designed for an IEEE two-column paper.

Outputs → experiments/figures/*.png
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "experiments"
FIG = EXP / "figures"
FIG.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.titlesize": 10,
    "axes.labelsize": 9,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#444",
    "axes.grid": True,
    "grid.color": "#e5e7eb",
    "grid.linewidth": 0.6,
})

C = dict(indigo="#4f46e5", violet="#7c3aed", teal="#0d9488", amber="#d97706",
         red="#dc2626", slate="#64748b", green="#16a34a", blue="#2563eb")


def save(fig, name):
    fig.savefig(FIG / name, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("  →", name)


# ── 1. confusion matrix ─────────────────────────────────────────────────────
def confusion():
    import csv
    rows = list(csv.reader(open(EXP / "confusion_matrix.csv")))
    labels = rows[0][1:]
    M = np.array([[int(x) for x in r[1:]] for r in rows[1:]])
    classes = [r[0] for r in rows[1:]]
    short = ["pothole", "garbage", "water", "light", "drain", "footpath", "review"]

    fig, ax = plt.subplots(figsize=(4.4, 3.7))
    norm = M / np.maximum(1, M.sum(axis=1, keepdims=True))
    im = ax.imshow(norm, cmap="Blues", vmin=0, vmax=1)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(short, rotation=30, ha="right")
    ax.set_yticks(range(len(classes)))
    ax.set_yticklabels(classes)
    ax.set_xlabel("Predicted"); ax.set_ylabel("True class")
    ax.grid(False)
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            if M[i, j]:
                ax.text(j, i, str(M[i, j]), ha="center", va="center",
                        color="white" if norm[i, j] > 0.55 else "#111", fontsize=8)
    ax.set_title("Confusion matrix — zero-shot CLIP (n=87)")
    cb = fig.colorbar(im, fraction=0.046, pad=0.04)
    cb.set_label("row-normalised", fontsize=8)
    fig.text(0.02, -0.02, '"review" = abstained by the ambiguity gate',
             fontsize=6.8, color="#666", ha="left")
    save(fig, "fig_confusion_matrix.png")


# ── 2. dedup threshold sweep ────────────────────────────────────────────────
def sweep():
    import csv
    rows = list(csv.DictReader(open(EXP / "dedup_sweep.csv")))
    radii = sorted({float(r["radius_m"]) for r in rows})
    vths = sorted({float(r["visual_th"]) for r in rows})
    F = np.zeros((len(vths), len(radii)))
    for r in rows:
        i = vths.index(float(r["visual_th"]))
        j = radii.index(float(r["radius_m"]))
        F[i, j] = max(F[i, j], float(r["f1"]))
    fig, ax = plt.subplots(figsize=(4.4, 3.2))
    im = ax.imshow(F, cmap="YlGnBu", aspect="auto", origin="lower", vmin=0.55, vmax=0.96)
    ax.set_xticks(range(len(radii))); ax.set_xticklabels([f"{r:.0f}" for r in radii])
    ax.set_yticks(range(len(vths))); ax.set_yticklabels([f"{v:.2f}" for v in vths])
    ax.set_xlabel("Geofence radius (m)"); ax.set_ylabel("Visual-similarity threshold")
    ax.grid(False)
    for i in range(len(vths)):
        for j in range(len(radii)):
            ax.text(j, i, f"{F[i,j]:.2f}", ha="center", va="center", fontsize=7,
                    color="white" if F[i, j] > 0.82 else "#222")
    # operating point
    j0, i0 = radii.index(80.0), vths.index(0.65)
    ax.add_patch(plt.Rectangle((j0 - .5, i0 - .5), 1, 1, fill=False, edgecolor=C["red"], lw=2))
    ax.set_title("Duplicate-detection F1 vs. thresholds\n(red = operating point)")
    cb = fig.colorbar(im, fraction=0.046, pad=0.04); cb.set_label("F1", fontsize=8)
    save(fig, "fig_dedup_sweep.png")


# ── 3. ablation bar chart ───────────────────────────────────────────────────
def ablation():
    import csv
    rows = list(csv.DictReader(open(EXP / "dedup_ablation.csv")))
    names = [r["configuration"].replace(" (proposed)", "") for r in rows]
    p = [float(r["precision"]) for r in rows]
    rc = [float(r["recall"]) for r in rows]
    f1 = [float(r["f1"]) for r in rows]
    x = np.arange(len(names)); w = 0.26
    fig, ax = plt.subplots(figsize=(5.2, 3.0))
    ax.bar(x - w, p, w, label="Precision", color=C["indigo"])
    ax.bar(x, rc, w, label="Recall", color=C["teal"])
    ax.bar(x + w, f1, w, label="F1", color=C["amber"])
    ax.set_xticks(x)
    ax.set_xticklabels([n.replace("+", "+\n") for n in names], fontsize=7.2)
    ax.set_ylim(0.5, 1.05); ax.set_ylabel("score"); ax.legend(frameon=False, ncol=3, fontsize=8)
    ax.set_title("Signal ablation at the operating point (80 m / 0.65 / 0.65)")
    save(fig, "fig_dedup_ablation.png")


# ── 4. latency percentiles ──────────────────────────────────────────────────
def latency():
    import csv
    v = np.array([float(r["latency_ms"]) for r in csv.DictReader(open(EXP / "latency_bench.csv"))])
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 2.9))
    xs = np.sort(v)
    ax1.plot(xs, np.linspace(0, 100, len(xs)), color=C["indigo"], lw=2)
    for q, c in [(50, C["green"]), (95, C["amber"]), (99, C["red"])]:
        y = np.percentile(v, q)
        ax1.axvline(y, ls="--", lw=1, color=c, label=f"p{q} = {y:.0f} ms")
    ax1.set_xlabel("end-to-end AI latency (ms)"); ax1.set_ylabel("percentile")
    ax1.set_title("Latency CDF (CPU, 3-task pipeline)"); ax1.legend(frameon=False, fontsize=7.5)
    ax2.hist(v, bins=12, color=C["violet"], alpha=.85, edgecolor="white")
    ax2.axvline(v.mean(), color=C["red"], ls="--", lw=1, label=f"mean {v.mean():.0f} ms")
    ax2.set_xlabel("latency (ms)"); ax2.set_ylabel("runs")
    ax2.set_title("Latency distribution (n=40)"); ax2.legend(frameon=False, fontsize=7.5)
    fig.tight_layout()
    save(fig, "fig_latency.png")


# ── 5. calibration curve ────────────────────────────────────────────────────
def calibration():
    d = json.load(open(EXP / "classification_metrics.json"))
    rel = d["reliability"]
    if not rel:
        return
    conf = [r[0] for r in rel]; acc = [r[1] for r in rel]; cnt = [r[2] for r in rel]
    fig, ax = plt.subplots(figsize=(3.6, 3.4))
    ax.plot([0, 1], [0, 1], ls="--", color=C["slate"], lw=1, label="perfect calibration")
    ax.plot(conf, acc, "o-", color=C["indigo"], lw=2, ms=5, label="CLIP + prompt-v2")
    for c, a, n in zip(conf, acc, cnt):
        ax.annotate(f"n={n}", (c, a), textcoords="offset points", xytext=(4, -9), fontsize=6.5, color="#666")
    ax.set_xlabel("predicted confidence"); ax.set_ylabel("empirical accuracy")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1.05)
    ax.set_title(f"Calibration (ECE = {d['ece']:.3f})")
    ax.legend(frameon=False, fontsize=7.5, loc="upper left")
    save(fig, "fig_calibration.png")


# ── 6. prompt ablation ──────────────────────────────────────────────────────
def prompt_ablation():
    p = EXP / "prompt_ablation.json"
    if not p.exists():
        return
    d = json.load(open(p))
    banks = list(d.keys())
    labels = ["v1\nbaseline", "v2\ndiscriminative"]
    val_f1 = [d[b]["val"]["macro_f1"] for b in banks]
    test_f1 = [d[b]["test"]["macro_f1"] for b in banks]
    val_acc = [d[b]["val"]["accuracy"] for b in banks]
    test_acc = [d[b]["test"]["accuracy"] for b in banks]
    x = np.arange(len(banks)); w = 0.2
    fig, ax = plt.subplots(figsize=(4.4, 2.9))
    ax.bar(x - 1.5 * w, val_acc, w, label="val acc", color="#c7d2fe")
    ax.bar(x - 0.5 * w, val_f1, w, label="val macro-F1", color=C["indigo"])
    ax.bar(x + 0.5 * w, test_acc, w, label="test acc", color="#99f6e4")
    ax.bar(x + 1.5 * w, test_f1, w, label="test macro-F1", color=C["teal"])
    for i, (a, f) in enumerate(zip(test_acc, test_f1)):
        ax.text(i + 0.5 * w, a + .02, f"{a:.2f}", ha="center", fontsize=7)
        ax.text(i + 1.5 * w, f + .02, f"{f:.2f}", ha="center", fontsize=7)
    ax.set_xticks(x); ax.set_xticklabels(labels)
    ax.set_ylim(0, 1.0); ax.set_ylabel("score")
    ax.legend(frameon=False, fontsize=7, ncol=2)
    ax.set_title("Prompt-engineering ablation (tuned on val only)")
    save(fig, "fig_prompt_ablation.png")


# ── 7. architecture diagram ─────────────────────────────────────────────────
def architecture():
    fig, ax = plt.subplots(figsize=(7.4, 4.6))
    ax.set_xlim(0, 100); ax.set_ylim(0, 64); ax.axis("off")

    def box(x, y, w, h, title, sub="", fc="#eef2ff", ec=C["indigo"], tc="#1e1b4b", fs=7.4):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5,rounding_size=1.5",
                                    fc=fc, ec=ec, lw=1.15))
        ax.text(x + w / 2, y + h - 3.0, title, ha="center", va="center", fontsize=fs, weight="bold", color=tc)
        if sub:
            ax.text(x + w / 2, y + h / 2 - 2.0, sub, ha="center", va="center", fontsize=6.0, color="#475569")

    def arrow(x1, y1, x2, y2, color="#94a3b8", ls="-", lw=1.15):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", color=color, lw=lw,
                                     linestyle=ls, mutation_scale=9, shrinkA=1, shrinkB=1))

    for y, lab in [(57, "CLIENT"), (40, "APPLICATION"), (20, "DATA & AI")]:
        ax.text(2.0, y, lab, fontsize=6.2, rotation=90, va="center", color="#94a3b8", weight="bold")

    # ── client tier ──
    box(11, 49, 25, 11, "Citizen SPA", "React 18 · Router · Axios")
    box(39, 49, 25, 11, "Officer Console", "department-scoped queue", "#f0fdfa", C["teal"], "#042f2e")
    box(67, 49, 25, 11, "Admin Analytics", "Recharts KPIs · audit", "#faf5ff", C["violet"], "#2e1065")

    # ── application tier ──
    box(11, 31, 81, 11, "Express API Gateway",
        "JWT + RBAC · Multer (8 MB) · validated transitions\nAuth · Complaints · Routing · Notifications · Analytics",
        "#f8fafc", "#94a3b8", "#0f172a", fs=8.0)

    # ── data tier ──
    box(13, 16.5, 23, 10, "Socket.IO", "user · dept · admin rooms", "#fffbeb", C["amber"], "#451a03")
    box(39, 16.5, 25, 10, "Redis cache*", "analytics TTL 30 s", "#fef2f2", C["red"], "#450a0a")
    box(67, 16.5, 25, 10, "PostgreSQL 15*", "users · complaints · history", "#eef2ff", C["blue"], "#172554")

    # ── AI tier ──
    box(11, 2.5, 40, 10.5, "AI Engine · FastAPI + ONNX Runtime",
        "CLIP ViT-B/32 · pHash · priority model", "#ecfdf5", C["green"], "#052e16", fs=7.6)
    box(56, 2.5, 36, 10.5, "Model & artefact store",
        "prompt bank · embeddings · experiments/", "#f8fafc", "#cbd5e1", "#334155", fs=7.0)

    arrow(23.5, 49, 23.5, 42.6)
    arrow(51.5, 49, 51.5, 42.6)
    arrow(79.5, 49, 79.5, 42.6)
    ax.text(51.5, 45.9, "REST + JWT", ha="center", fontsize=6.0, color="#64748b",
            bbox=dict(fc="white", ec="none", pad=1.2))

    # API → data tier (vertical, no crossings)
    arrow(24.5, 31, 24.5, 27.0)
    arrow(51.5, 31, 51.5, 27.0, color="#cbd5e1", ls="--")
    arrow(79.5, 31, 79.5, 27.0, color="#cbd5e1", ls="--")
    ax.text(25.6, 29.0, "events", fontsize=5.6, color="#64748b")
    ax.text(52.6, 29.0, "cache ops", fontsize=5.6, color="#94a3b8")
    ax.text(80.6, 29.0, "SQL", fontsize=5.6, color="#94a3b8")

    # API → AI engine (lanes drawn in the margin left of the data tier)
    arrow(9.6, 31, 9.6, 7.7, color=C["green"], lw=1.6)
    ax.text(8.4, 20.0, "POST /v1/analyze", fontsize=5.8, color=C["green"], rotation=90,
            va="center", ha="center")

    # AI ↔ artefacts
    arrow(51.4, 7.7, 55.6, 7.7, color=C["green"])
    ax.text(53.5, 9.0, "load", fontsize=5.4, color="#64748b", ha="center")

    ax.text(97, 0.6, "* production profile (Level-2 demonstrator runs in-process)", ha="right", fontsize=5.6, color="#94a3b8")
    save(fig, "fig_architecture.png")


# ── 8. three-task pipeline ──────────────────────────────────────────────────
def pipeline():
    fig, ax = plt.subplots(figsize=(7.4, 2.35))
    ax.set_xlim(0, 100); ax.set_ylim(0, 28); ax.axis("off")

    stages = [
        ("Image + GPS", "multipart\nupload ≤ 8 MB", "#f8fafc", "#94a3b8"),
        ("① Classify", "CLIP 512-d\n6-class prompt bank", "#eef2ff", C["indigo"]),
        ("② Deduplicate", "visual ⊕ pHash\n⊕ 80 m geofence", "#fef3c7", C["amber"]),
        ("③ Prioritise", "P = Bc+Cb+Lb+Db\nband + SLA hours", "#ecfdf5", C["green"]),
        ("Route", "category → dept\nO(1) lookup", "#f0fdfa", C["teal"]),
        ("Persist + Notify", "ticket + Socket.IO\nroom broadcast", "#faf5ff", C["violet"]),
    ]
    w, gap, x = 14.2, 2.7, 1.0
    for title, sub, fc, ec in stages:
        ax.add_patch(FancyBboxPatch((x, 8), w, 14, boxstyle="round,pad=0.3,rounding_size=1.3",
                                    fc=fc, ec=ec, lw=1.25))
        ax.text(x + w / 2, 18.6, title, ha="center", va="center", fontsize=6.6, weight="bold", color="#0f172a")
        ax.text(x + w / 2, 12.4, sub, ha="center", va="center", fontsize=5.4, color="#475569", linespacing=1.45)
        if x + w + gap < 99:
            ax.add_patch(FancyArrowPatch((x + w + 0.15, 15), (x + w + gap - 0.15, 15), arrowstyle="-|>",
                                         color="#94a3b8", lw=1.1, mutation_scale=8))
        x += w + gap

    ax.text(50, 3.6, "p50 ≈ 166 ms   ·   p95 ≈ 220 ms   ·   CPU-only (no GPU required)",
            ha="center", fontsize=6.6, color=C["indigo"], weight="bold")
    ax.annotate("", xy=(18.3, 22.3), xytext=(18.3, 24.6),
                arrowprops=dict(arrowstyle="-", lw=0.7, ls=":", color="#cbd5e1"))
    ax.text(19.2, 24.9, "one vision pass serves both ① and ②", fontsize=5.4, color="#94a3b8")
    save(fig, "fig_pipeline.png")


# ── 9. robustness ───────────────────────────────────────────────────────────
def robustness():
    d = json.load(open(EXP / "classification_metrics.json"))
    rb = d["robustness_by_degradation"]
    fig, ax = plt.subplots(figsize=(3.4, 2.6))
    ks = list(rb.keys()); vs = [rb[k] for k in ks]
    bars = ax.bar(["original", "low light\n(×0.78)", "motion blur\n(σ=1.6)"], vs,
                  color=[C["indigo"], "#818cf8", C["teal"]])
    for b, v in zip(bars, vs):
        ax.text(b.get_x() + b.get_width() / 2, v + .015, f"{v*100:.1f}%", ha="center", fontsize=7.5, weight="bold")
    ax.set_ylim(0, 1); ax.set_ylabel("top-1 accuracy")
    ax.set_title("Degradation robustness")
    save(fig, "fig_robustness.png")


# ── 10. priority surfaces ───────────────────────────────────────────────────
def priority():
    import sys
    sys.path.insert(0, str(ROOT / "ai-engine"))
    from app.priority import compute_priority
    confs = np.linspace(0.5, 0.99, 40)
    cats = ["water_leak", "drainage", "pothole", "garbage", "streetlight", "footpath"]
    fig, ax = plt.subplots(figsize=(4.4, 2.9))
    for c, col in zip(cats, [C["blue"], C["teal"], C["amber"], C["green"], "#ca8a04", C["violet"]]):
        ys = [compute_priority(c, x, 2, False).score for x in confs]
        ax.plot(confs, ys, lw=1.8, color=col, label=c.replace("_", " "))
    for th, lab in [(80, "Critical"), (65, "High"), (45, "Medium")]:
        ax.axhline(th, ls=":", lw=.8, color="#9ca3af")
        ax.text(0.505, th + 1, lab, fontsize=6.2, color="#6b7280")
    ax.set_xlabel("model confidence"); ax.set_ylabel("priority score P")
    ax.set_title("Priority response surface (nearby=2, no duplicate)")
    ax.legend(frameon=False, fontsize=6.3, ncol=2, loc="lower right")
    save(fig, "fig_priority_surface.png")


if __name__ == "__main__":
    print("Generating figures →", FIG)
    for fn in [confusion, sweep, ablation, latency, calibration, prompt_ablation,
               architecture, pipeline, robustness, priority]:
        try:
            fn()
        except Exception as e:
            print("  ✗", fn.__name__, e)
    print("done")
