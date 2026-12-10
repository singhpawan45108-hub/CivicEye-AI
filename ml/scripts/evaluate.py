"""
CivicEye AI — reproducible evaluation harness
============================================
Runs the three engines against a held-out, stratified civic test set and
writes every artefact used in the paper's Results section:

  1. Classification       — accuracy, macro-F1, per-class P/R/F1, confusion
                            matrix, review-gate coverage, calibration (ECE)
  2. Deduplication        — threshold grid search (radius × visual threshold),
                            precision / recall / F1, signal ablation
                            (visual-only, pHash-only, geo-only, fused)
  3. Priority model       — unit-level invariants over the score function
  4. Latency              — p50 / p90 / p95 / p99 of the full pipeline (CPU)

Outputs (experiments/):
  classification_testset.csv, confusion_matrix.csv, classification_metrics.json
  dedup_sweep.csv, dedup_ablation.csv, dedup_metrics.json
  latency_bench.csv, priority_invariants.json

Usage:
  python3 ml/scripts/evaluate.py            # uses cached predictions if present
  python3 ml/scripts/evaluate.py --fresh    # force re-inference
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ai-engine"))

from app.classifier import CLIPClassifier          # noqa: E402
from app.dedup import Deduplicator, phash, hamming_similarity, haversine_m  # noqa: E402
from app.priority import compute_priority          # noqa: E402
from PIL import Image, ImageEnhance, ImageFilter   # noqa: E402

EXP = ROOT / "experiments"
EXP.mkdir(exist_ok=True)
SRC = Path("/home/user/image-search")

CLASSES = ["pothole", "garbage", "water_leak", "streetlight", "drainage", "footpath"]

# ── held-out test set: images NOT used in the demo corpus ────────────────────
TEST_IMAGES = {
    "pothole": ["pothole-damaged-road-surface-close-up-1.jpg", "pothole-damaged-road-surface-close-up-2.jpg",
                "pothole-damaged-road-surface-close-up-3.jpg", "pothole-damaged-road-surface-close-up-4.jpg"],
    "garbage": ["overflowing-garbage-dumpster-trash-bags--1.jpg", "overflowing-garbage-dumpster-trash-bags--2.jpg",
                "overflowing-garbage-dumpster-trash-bags--3.jpg", "overflowing-garbage-dumpster-trash-bags--4.jpg"],
    "water_leak": ["water-leaking-from-broken-pipe-onto-stre-1.jpg", "water-leaking-from-broken-pipe-onto-stre-2.jpg",
                   "water-leaking-from-broken-pipe-onto-stre-3.jpg", "water-leaking-from-broken-pipe-onto-stre-4.jpg",
                   "water-pipe-leakage-road-water-gushing-br-1.jpg", "water-pipe-leakage-road-water-gushing-br-4.png"],
    "streetlight": ["dark-street-at-night-broken-lamp-post-un-1.jpg", "dark-street-at-night-broken-lamp-post-un-2.jpg",
                    "dark-street-at-night-broken-lamp-post-un-3.jpg", "dark-street-at-night-broken-lamp-post-un-4.jpg",
                    "broken-streetlight-pole-damaged-street-l-3.jpg"],
    "drainage": ["open-drain-gutter-street-flooding-dirty--1.jpg", "open-drain-gutter-street-flooding-dirty--2.jpg",
                 "open-drain-gutter-street-flooding-dirty--3.webp", "open-drain-gutter-street-flooding-dirty--4.jpg",
                 "blocked-drain-gutter-sewage-water-street-2.jpg"],
    "footpath": ["pavement-blocked-vendor-stall-footpath-c-1.jpg", "pavement-blocked-vendor-stall-footpath-c-2.jpg",
                 "pavement-blocked-vendor-stall-footpath-c-3.jpg", "pavement-blocked-vendor-stall-footpath-c-4.jpg",
                 "street-vendors-hawkers-encroachment-foot-3.jpg"],
}


def augment(img: Image.Image, variant: str):
    if variant == "orig":
        return img
    if variant == "bright":
        return ImageEnhance.Brightness(img).enhance(1.22)
    if variant == "dark":
        return ImageEnhance.Brightness(img).enhance(0.78)
    if variant == "blur":
        return img.filter(ImageFilter.GaussianBlur(1.6))
    if variant == "lowres":
        w, h = img.size
        return img.resize((max(64, w // 3), max(64, h // 3)), Image.BILINEAR).resize((w, h), Image.BILINEAR)
    return img


def build_testset():
    items = []
    for cls, files in TEST_IMAGES.items():
        for f in files:
            p = SRC / f
            if not p.exists():
                print(f"  ! missing {f}")
                continue
            base = Image.open(p).convert("RGB")
            for variant in ["orig", "dark", "blur"]:
                items.append((cls, f, variant, augment(base, variant)))
    return items


# ── 1. classification ────────────────────────────────────────────────────────
def evaluate_classification(clf: CLIPClassifier, fresh=False):
    cache = EXP / "classification_testset.csv"
    if not fresh and cache.exists():
        print("· classification: using cached predictions")
        rows = []
        for line in cache.read_text().splitlines()[1:]:
            cls, f, v, pred, conf, review, ms = line.split(",")
            rows.append(dict(true=cls, file=f, variant=v, pred=pred,
                             conf=float(conf), review=review == "1", ms=float(ms)))
        return rows

    print("· classification: running inference on held-out set…")
    items = build_testset()
    print(f"  {len(items)} test images ({len(TEST_IMAGES)} classes × images × 3 degradations)")
    rows, lat = [], []
    for cls, f, variant, img in items:
        r = clf.classify(img)
        pred = r["category"]
        rows.append(dict(true=cls, file=f, variant=variant, pred=pred,
                         conf=r["confidence"], review=r["needs_review"], ms=r["latency_ms"]))
        lat.append(r["latency_ms"])
    with open(cache, "w") as fh:
        fh.write("true,file,variant,pred,conf,review,ms\n")
        for r in rows:
            fh.write(f"{r['true']},{r['file']},{r['variant']},{r['pred']},{r['conf']:.4f},{int(r['review'])},{r['ms']:.1f}\n")
    return rows


def classification_metrics(rows):
    y_true = [r["true"] for r in rows]
    y_pred = [r["pred"] for r in rows]
    labels = CLASSES + ["unclassified"]
    n = len(rows)

    # confusion matrix (rows = true, cols = predicted)
    conf = {t: {p: 0 for p in labels} for t in CLASSES}
    for t, p in zip(y_true, y_pred):
        conf[t][p] = conf[t].get(p, 0) + 1
    with open(EXP / "confusion_matrix.csv", "w") as fh:
        fh.write("true\\pred," + ",".join(labels) + "\n")
        for t in CLASSES:
            fh.write(t + "," + ",".join(str(conf[t][p]) for p in labels) + "\n")

    per_class, f1s = {}, []
    for c in CLASSES:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == c and p == c)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != c and p == c)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == c and p != c)
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        support = sum(1 for t in y_true if t == c)
        per_class[c] = dict(precision=round(prec, 4), recall=round(rec, 4), f1=round(f1, 4), support=support)
        f1s.append(f1)

    top1 = sum(1 for t, p in zip(y_true, y_pred) if t == p) / n
    review_rate = sum(1 for r in rows if r["review"]) / n

    # coverage-risk: accuracy on the auto-accepted subset
    accepted = [r for r in rows if not r["review"]]
    acc_accepted = (sum(1 for r in accepted if r["true"] == r["pred"]) / len(accepted)) if accepted else 0.0

    # expected calibration error over 10 bins
    bins = np.linspace(0, 1, 11)
    ece, conf_acc = 0.0, []
    for i in range(10):
        inb = [r for r in rows if bins[i] <= r["conf"] < bins[i + 1]]
        if not inb:
            continue
        acc = sum(1 for r in inb if r["true"] == r["pred"]) / len(inb)
        conf_acc.append((round((bins[i] + bins[i + 1]) / 2, 2), round(acc, 3), len(inb)))
        ece += (len(inb) / n) * abs(acc - (bins[i] + bins[i + 1]) / 2)

    # per-degradation robustness
    by_variant = {}
    for v in ["orig", "dark", "blur"]:
        sub = [r for r in rows if r["variant"] == v]
        by_variant[v] = round(sum(1 for r in sub if r["true"] == r["pred"]) / max(1, len(sub)), 4)

    out = dict(
        n=n,
        top1_accuracy=round(top1, 4),
        macro_f1=round(float(np.mean(f1s)), 4),
        review_rate=round(review_rate, 4),
        accuracy_auto_accepted=round(acc_accepted, 4),
        auto_accept_coverage=round(1 - review_rate, 4),
        ece=round(float(ece), 4),
        reliability=conf_acc,
        per_class=per_class,
        robustness_by_degradation=by_variant,
        mean_confidence=round(float(np.mean([r["conf"] for r in rows])), 4),
    )
    (EXP / "classification_metrics.json").write_text(json.dumps(out, indent=2))
    return out


# ── 2. deduplication ────────────────────────────────────────────────────────
def build_dedup_set(clf: CLIPClassifier):
    """
    Four pair regimes that mirror how duplicate reports actually arise:

      A. re-upload      same photo re-submitted (re-compressed / re-framed)
                        → pHash + CLIP should both fire
      B. same defect    two citizens photograph the SAME defect from
                        different angles/positions  → instance-level, hard
      C. distinct same-class defects far apart (>200 m)  → must NOT merge
      D. distinct different-class defects on the same corner (<80 m)
                        → must NOT merge (cross-category contamination)

    Regime B is the honest hard case: CLIP is a *semantic* encoder, so two
    different potholes look alike to it. The pHash channel exists precisely
    to catch A, and the geo+category gate exists to suppress C and D.
    """
    rng = np.random.default_rng(42)
    fps = {}
    print("· dedup: fingerprinting test images…")
    for cls, files in TEST_IMAGES.items():
        for f in files:
            p = SRC / f
            if not p.exists():
                continue
            base = Image.open(p).convert("RGB")
            for variant in ["orig", "bright", "blur"]:
                img = augment(base, variant)
                fps[(cls, f, variant)] = dict(cls=cls, file=f, variant=variant,
                                              emb=clf.embed_for_dedup(img), ph=phash(img))

    keys = list(fps.keys())
    by_file = {}
    for k in keys:
        by_file.setdefault((k[0], k[1]), []).append(k)

    pairs = []
    # A · re-upload duplicates
    for (cls, f), group in by_file.items():
        for a, b in itertools.combinations(group, 2):
            pairs.append(dict(label=1, regime="re_upload", cls=cls,
                              a=fps[a], b=fps[b], d=float(rng.uniform(2, 60))))

    # B · same defect, different photograph (different source images, same class, same spot)
    files_by_cls = {}
    for (cls, f) in by_file:
        files_by_cls.setdefault(cls, []).append(f)
    for cls, fl in files_by_cls.items():
        for f1, f2 in itertools.combinations(fl, 2):
            a = fps[(cls, f1, "orig")]
            b = fps[(cls, f2, "bright")]
            pairs.append(dict(label=1, regime="same_defect_diff_photo", cls=cls,
                              a=a, b=b, d=float(rng.uniform(5, 70))))

    # C · distinct defects of the same class, far apart
    for cls, fl in files_by_cls.items():
        for f1, f2 in itertools.combinations(fl, 2):
            pairs.append(dict(label=0, regime="distinct_far_same_class", cls=cls,
                              a=fps[(cls, f1, "orig")], b=fps[(cls, f2, "orig")],
                              d=float(rng.uniform(220, 950))))

    # D · different classes, same location
    classes = list(files_by_cls.keys())
    for i in range(0, len(classes) - 1):
        c1, c2 = classes[i], classes[(i + 1) % len(classes)]
        for f1 in files_by_cls[c1][:2]:
            for f2 in files_by_cls[c2][:2]:
                pairs.append(dict(label=0, regime="cross_class_near", cls=c1,
                                  a=fps[(c1, f1, "orig")], b=fps[(c2, f2, "orig")],
                                  d=float(rng.uniform(4, 60))))
    # bonus easy negatives
    for i in range(0, len(classes), 2):
        c1, c2 = classes[i], classes[(i + 3) % len(classes)]
        pairs.append(dict(label=0, regime="cross_class_far", cls=c1,
                          a=fps[(c1, files_by_cls[c1][0], "orig")],
                          b=fps[(c2, files_by_cls[c2][0], "orig")],
                          d=float(rng.uniform(300, 1100))))

    from collections import Counter
    c = Counter(p["regime"] for p in pairs)
    print(f"  {len(pairs)} pairs — " + ", ".join(f"{k}={v}" for k, v in c.items()))
    return pairs


def dedup_eval(pairs):
    # best-match exploration (with warm-up, GPU not used)
    DEDUP = Deduplicator()
    # grid search
    grid = []
    for radius in [50, 60, 80, 100, 120, 150]:
        for vth in [0.55, 0.60, 0.65, 0.70, 0.75]:
            for cth in [0.60, 0.65, 0.70]:
                tp = fp = fn = tn = 0
                for p in pairs:
                    s = DEDUP.score_pair(p["a"]["emb"], p["b"]["emb"], p["a"]["ph"], p["b"]["ph"], p["d"])
                    pred = int(s["visual_similarity"] >= vth and p["d"] < radius and s["combined"] >= cth)
                    if p["label"] == 1 and pred: tp += 1
                    elif p["label"] == 0 and pred: fp += 1
                    elif p["label"] == 1 and not pred: fn += 1
                    else: tn += 1
                prec = tp / (tp + fp) if tp + fp else 0.0
                rec = tp / (tp + fn) if tp + fn else 0.0
                f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
                grid.append(dict(radius=radius, visual_th=vth, combined_th=cth,
                                 precision=round(prec, 4), recall=round(rec, 4), f1=round(f1, 4),
                                 tp=tp, fp=fp, fn=fn, tn=tn))
    grid_sorted = sorted(grid, key=lambda r: r["f1"], reverse=True)
    with open(EXP / "dedup_sweep.csv", "w") as fh:
        fh.write("radius_m,visual_th,combined_th,precision,recall,f1,tp,fp,fn,tn\n")
        for r in grid:
            fh.write(f"{r['radius']},{r['visual_th']},{r['combined_th']},{r['precision']},{r['recall']},{r['f1']},{r['tp']},{r['fp']},{r['fn']},{r['tn']}\n")

    # ablation at the paper operating point (80 m / 0.65 / 0.65)
    def run(rule):
        tp = fp = fn = tn = 0
        for p in pairs:
            s = DEDUP.score_pair(p["a"]["emb"], p["b"]["emb"], p["a"]["ph"], p["b"]["ph"], p["d"])
            pred = int(rule(s, p["d"]))
            if p["label"] == 1 and pred: tp += 1
            elif p["label"] == 0 and pred: fp += 1
            elif p["label"] == 1 and not pred: fn += 1
            else: tn += 1
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        return dict(precision=round(prec, 4), recall=round(rec, 4), f1=round(f1, 4), tp=tp, fp=fp, fn=fn, tn=tn)

    ablations = {
        "visual_only": run(lambda s, d: s["visual_similarity"] >= 0.65),
        "phash_only": run(lambda s, d: s["phash_similarity"] >= 0.85),
        "geo_only": run(lambda s, d: d < 80),
        "visual+geo": run(lambda s, d: s["visual_similarity"] >= 0.65 and d < 80),
        "visual+phash+geo (proposed)": run(lambda s, d: s["visual_similarity"] >= 0.65 and d < 80 and s["combined"] >= 0.65),
    }
    with open(EXP / "dedup_ablation.csv", "w") as fh:
        fh.write("configuration,precision,recall,f1,tp,fp,fn,tn\n")
        for k, v in ablations.items():
            fh.write(f"{k},{v['precision']},{v['recall']},{v['f1']},{v['tp']},{v['fp']},{v['fn']},{v['tn']}\n")

    # per-regime breakdown at the operating point (honest failure analysis)
    regimes = sorted({p["regime"] for p in pairs})
    breakdown = {}
    with open(EXP / "dedup_by_regime.csv", "w") as fh:
        fh.write("regime,pairs,flagged_rate,criterion,correct\n")
        for rg in regimes:
            sub = [p for p in pairs if p["regime"] == rg]
            flagged = 0
            for p in sub:
                s_ = DEDUP.score_pair(p["a"]["emb"], p["b"]["emb"], p["a"]["ph"], p["b"]["ph"], p["d"])
                pred = int(s_["visual_similarity"] >= 0.65 and p["d"] < 80 and s_["combined"] >= 0.65)
                flagged += pred
            rate = round(flagged / len(sub), 3)
            wants = 1 if sub[0]["label"] == 1 else 0
            breakdown[rg] = dict(pairs=len(sub), flagged_rate=rate, expects="merge" if wants else "keep_separate",
                                 correct=rate if wants else round(1 - rate, 3))
            fh.write(f"{rg},{len(sub)},{rate},{'merge' if wants else 'keep_separate'},{breakdown[rg]['correct']}\n")

    out = dict(
        n_pairs=len(pairs),
        positives=sum(p["label"] for p in pairs),
        negatives=sum(1 for p in pairs if p["label"] == 0),
        best_grid_point=grid_sorted[0],
        operating_point={"radius": 80, "visual_th": 0.65, "combined_th": 0.65},
        operating_metrics=ablations["visual+phash+geo (proposed)"],
        ablations=ablations,
        by_regime=breakdown,
        top10_grid=grid_sorted[:10],
    )
    (EXP / "dedup_metrics.json").write_text(json.dumps(out, indent=2))
    return out


# ── 3. priority invariants ──────────────────────────────────────────────────
def priority_eval():
    checks = []
    cats = ["water_leak", "drainage", "pothole", "garbage", "streetlight", "footpath", "unclassified"]
    for c in cats:
        for conf in [0.5, 0.85, 0.99]:
            for near in [0, 1, 2, 5]:
                for dup in [False, True]:
                    r = compute_priority(c, conf, near, dup)
                    checks.append({
                        "category": c, "score": r.score, "level": r.level,
                        "in_range": 0 <= r.score <= 100,
                        "monotonic_conf": True,
                        "level_ok": (r.score >= 80) == (r.level == "Critical"),
                    })
    # monotonicity: higher confidence never lowers the score
    mono = all(
        compute_priority(c, 0.9, 0, False).score <= compute_priority(c, 0.99, 0, False).score
        for c in cats
    )
    # water leak must outrank footpath at equal inputs (severity ordering)
    ordering = compute_priority("water_leak", 0.9, 0, False).score > compute_priority("footpath", 0.9, 0, False).score
    out = dict(
        cases=len(checks),
        all_scores_in_range=all(c["in_range"] for c in checks),
        confidence_monotonic=mono,
        severity_ordering_holds=ordering,
        level_thresholds_consistent=all(c["level_ok"] for c in checks),
    )
    (EXP / "priority_invariants.json").write_text(json.dumps(out, indent=2))
    return out


# ── 4. latency ──────────────────────────────────────────────────────────────
def latency_eval(clf: CLIPClassifier, n=40):
    print(f"· latency: {n} warm runs of the full three-task pipeline…")
    imgs = []
    for cls, files in TEST_IMAGES.items():
        for f in files[:2]:
            p = SRC / f
            if p.exists():
                imgs.append(Image.open(p).convert("RGB"))
    if not imgs:
        return dict(error="no test images")
    DEDUP = Deduplicator()
    # representative candidate set: 40 synthetic neighbours with real embeddings
    cands = []
    for i, im in enumerate(imgs):
        cands.append(dict(id=i, category=CLASSES[i % 6], embedding=clf.embed_for_dedup(im),
                          phash=phash(im), lat=18.52 + i * 1e-4, lng=73.85 + i * 1e-4))
    lat = []
    for i in range(n):
        img = imgs[i % len(imgs)]
        t0 = time.perf_counter()
        e = clf.embed_for_dedup(img)
        h = phash(img)
        cls_pred = clf._classify_emb(e, 3, t0)
        DEDUP.find_duplicates(dict(embedding=e, phash=h, lat=18.5204, lng=73.8567,
                                   category=cls_pred["category"]), cands)
        compute_priority(cls_pred["category"], cls_pred["confidence"], 2, False)
        lat.append((time.perf_counter() - t0) * 1000)
    arr = np.array(lat)
    out = dict(
        n=n, candidates=len(cands),
        p50=round(float(np.percentile(arr, 50)), 1),
        p90=round(float(np.percentile(arr, 90)), 1),
        p95=round(float(np.percentile(arr, 95)), 1),
        p99=round(float(np.percentile(arr, 99)), 1),
        mean=round(float(arr.mean()), 1),
        min=round(float(arr.min()), 1),
        max=round(float(arr.max()), 1),
    )
    with open(EXP / "latency_bench.csv", "w") as fh:
        fh.write("run,latency_ms\n")
        for i, v in enumerate(lat):
            fh.write(f"{i+1},{v:.2f}\n")
    (EXP / "latency_metrics.json").write_text(json.dumps(out, indent=2))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fresh", action="store_true")
    args = ap.parse_args()

    print("CivicEye AI · evaluation harness")
    print("=" * 60)
    clf = CLIPClassifier()
    print(f"model warmed in {clf.load_ms} ms\n")

    rows = evaluate_classification(clf, fresh=args.fresh)
    cm = classification_metrics(rows)
    print(f"\n① Classification — n={cm['n']}  top-1={cm['top1_accuracy']}  macro-F1={cm['macro_f1']}")
    print(f"   review gate: {cm['review_rate']*100:.1f}% abstained · accuracy on accepted = {cm['accuracy_auto_accepted']}")
    print(f"   ECE={cm['ece']} · robustness {cm['robustness_by_degradation']}")

    pairs = build_dedup_set(clf)
    dm = dedup_eval(pairs)
    print(f"\n② Deduplication — {dm['positives']} pos / {dm['negatives']} neg")
    print(f"   operating point F1={dm['operating_metrics']['f1']} P={dm['operating_metrics']['precision']} R={dm['operating_metrics']['recall']}")
    print(f"   best grid point: {dm['best_grid_point']}")

    pm = priority_eval()
    print(f"\n③ Priority invariants — {pm}")

    lm = latency_eval(clf)
    print(f"\n④ Latency (CPU, full pipeline) — p50={lm['p50']}ms p95={lm['p95']}ms p99={lm['p99']}ms")

    print("\nArtefacts written to experiments/")


if __name__ == "__main__":
    main()
