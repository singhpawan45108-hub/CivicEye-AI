"""
Prompt-engineering ablation for the zero-shot classifier
=========================================================
Question: can the confusable classes (drainage ↔ water_leak ↔ pothole) be
separated by better text prompts, without any gradient updates?

Protocol (no test-set leakage):
  · split each class's images into VAL  (first 40%) and TEST (remaining 60%)
  · tune ONLY on VAL: compare baseline prompt bank vs a discriminative
    prompt bank that encodes distinguishing visual evidence
  · report both banks on VAL and TEST; the final bank ships only if it
    improves VAL macro-F1, and TEST numbers are reported untouched.

Writes experiments/prompt_ablation.csv + prompt_ablation.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ai-engine"))
sys.path.insert(0, str(ROOT / "ml" / "scripts"))

from app.classifier import CLIPClassifier  # noqa: E402
from evaluate import TEST_IMAGES, CLASSES, augment, SRC, EXP  # noqa: E402

# ── baseline bank (v1 — the version in the first prototype) ─────────────────
BASELINE = {
    "pothole": [
        "a photo of a pothole on a road",
        "damaged road surface with a hole",
        "broken asphalt street",
    ],
    "garbage": [
        "a pile of garbage on the street",
        "an overflowing dustbin",
        "trash and plastic waste on the ground",
    ],
    "water_leak": [
        "a leaking water pipe",
        "water flowing from a broken pipeline",
        "a burst pipe spraying water",
    ],
    "streetlight": [
        "a damaged streetlight pole",
        "a broken street lamp",
        "a dark street at night without light",
    ],
    "drainage": [
        "a blocked drain",
        "an open drainage channel",
        "a gutter on the street",
    ],
    "footpath": [
        "a footpath blocked by vendors",
        "a sidewalk with hawkers",
        "a pavement occupied by stalls",
    ],
}

# ── v2: discriminative bank — each prompt names evidence that the OTHER
#        confusable classes do NOT have ────────────────────────────────────
DISCRIMINATIVE = {
    "pothole": [
        "a dry hole or crater in an asphalt road surface",
        "broken cracked tarmac on a street with loose gravel and no water",
        "a deep pothole in a paved road, viewed from a car or a person walking",
        "damaged asphalt carriageway with a sunken patch",
        "a road surface crumbling into a pit",
        "rough broken black road with a hole in the ground",
    ],
    "garbage": [
        "a pile of plastic bags and household rubbish dumped on a street",
        "an overflowing municipal dustbin with waste spilling out",
        "a heap of mixed solid waste, food waste and packaging on the road",
        "litter scattered beside a footpath with stray dogs",
        "a garbage dump on a city street corner",
        "uncollected trash bags piled on a pavement",
    ],
    "water_leak": [
        "clean drinking water spraying out of a burst water pipe",
        "a geyser of water gushing from a ruptured pipeline on the street",
        "a broken water main flooding a road with clear water",
        "water pouring from an open hydrant or valve onto a road",
        "a leaking pipe with pressurised jet of water, no rubbish present",
        "street flooded by water escaping from a broken supply line",
    ],
    "streetlight": [
        "a tall metal street light pole on a roadside",
        "a lamp post with a luminaire hanging over a road",
        "a street lamp at night glowing over an empty road",
        "a leaning or damaged electric pole carrying a street light",
        "a public lighting fixture beside a footpath",
        "a road at night lit only by a single street lamp",
    ],
    "drainage": [
        "an open roadside gutter or drain full of dirty black water",
        "a storm drain choked with plastic bags, silt and rubbish",
        "a concrete drainage channel overflowing with sewage onto the street",
        "a manhole or drain cover surrounded by stagnant dirty water",
        "a clogged nala beside a road with garbage floating in it",
        "a deep open sewer channel next to a footpath",
    ],
    "footpath": [
        "street vendors selling from carts and stalls on a pavement",
        "a narrow footpath crowded with hawkers and merchandise",
        "shops with goods spilling out onto a pedestrian walkway",
        "a sidewalk obstructed by parked two wheelers and vendor stalls",
        "pedestrians forced to walk on the road because the pavement is occupied",
        "a public footpath covered by tarpaulin market stalls",
    ],
}


def build_items():
    val, test = [], []
    for cls, files in TEST_IMAGES.items():
        present = [f for f in files if (SRC / f).exists()]
        cut = max(1, int(round(len(present) * 0.4)))
        for i, f in enumerate(present):
            base = Image.open(SRC / f).convert("RGB")
            for variant in ["orig", "dark", "blur"]:
                item = (cls, f, augment(base, variant))
                (val if i < cut else test).append(item)
    return val, test


def set_bank(clf: CLIPClassifier, bank: dict):
    from app import classifier as C
    C.CLASS_PROMPTS.clear()
    C.CLASS_PROMPTS.update(bank)
    clf._prompt_bank = clf._build_prompt_bank()


def score(clf: CLIPClassifier, items):
    y_true, y_pred = [], []
    for cls, _f, img in items:
        r = clf.classify(img)
        y_true.append(cls)
        y_pred.append(r["category"])
    acc = float(np.mean([t == p for t, p in zip(y_true, y_pred)]))
    f1s = []
    for c in CLASSES:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == c and p == c)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != c and p == c)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == c and p != c)
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1s.append(2 * prec * rec / (prec + rec) if prec + rec else 0.0)
    drain_support = sum(1 for t in y_true if t == "drainage")
    recall_drain = (sum(1 for t, p in zip(y_true, y_pred) if t == "drainage" and p == "drainage")
                    / drain_support) if drain_support else 0.0
    return dict(n=len(items), accuracy=round(acc, 4), macro_f1=round(float(np.mean(f1s)), 4),
                drainage_recall=round(recall_drain, 4), y_true=y_true, y_pred=y_pred)


def main():
    clf = CLIPClassifier()
    val, test = build_items()
    print(f"val={len(val)}  test={len(test)}")

    rows = []
    results = {}
    for name, bank in [("v1_baseline", BASELINE), ("v2_discriminative", DISCRIMINATIVE)]:
        set_bank(clf, bank)
        rv = score(clf, val)
        rt = score(clf, test)
        rows.append(dict(bank=name, split="val", n=rv["n"], accuracy=rv["accuracy"],
                         macro_f1=rv["macro_f1"], drainage_recall=rv["drainage_recall"]))
        rows.append(dict(bank=name, split="test", n=rt["n"], accuracy=rt["accuracy"],
                         macro_f1=rt["macro_f1"], drainage_recall=rt["drainage_recall"]))
        results[name] = dict(val={k: v for k, v in rv.items() if not k.startswith("y_")},
                             test={k: v for k, v in rt.items() if not k.startswith("y_")})
        print(f"{name:20s} VAL acc={rv['accuracy']:.3f} f1={rv['macro_f1']:.3f} "
              f"drainRec={rv['drainage_recall']:.2f} | TEST acc={rt['accuracy']:.3f} f1={rt['macro_f1']:.3f} "
              f"drainRec={rt['drainage_recall']:.2f}")

    with open(EXP / "prompt_ablation.csv", "w") as fh:
        fh.write("bank,split,n,accuracy,macro_f1,drainage_recall\n")
        for r in rows:
            fh.write(f"{r['bank']},{r['split']},{r['n']},{r['accuracy']},{r['macro_f1']},{r['drainage_recall']}\n")
    (EXP / "prompt_ablation.json").write_text(json.dumps(results, indent=2))
    print("\nwrote experiments/prompt_ablation.{csv,json}")


if __name__ == "__main__":
    main()
