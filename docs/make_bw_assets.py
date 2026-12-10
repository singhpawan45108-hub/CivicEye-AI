"""
Convert every figure, diagram and screenshot used in the report to a
print-safe black-and-white (grayscale) version, matching the MIT-WPU
official report format.

    python3 docs/make_bw_assets.py

Output:
  deliverables/report/assets/fig_bw/*.png    ← result figures (from experiments/figures)
  deliverables/report/assets/dia_bw/*.png    ← UML / design diagrams
  deliverables/report/assets/shot_bw/*.jpg    ← application screenshots
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageEnhance, ImageOps

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "experiments" / "figures"
DIA = ROOT / "deliverables" / "diagrams"
SHOT = ROOT / "deliverables" / "screenshots"
OUT = ROOT / "deliverables" / "report" / "assets"

(OUT / "fig_bw").mkdir(parents=True, exist_ok=True)
(OUT / "dia_bw").mkdir(parents=True, exist_ok=True)
(OUT / "shot_bw").mkdir(parents=True, exist_ok=True)


def bw(path: Path, out: Path, *, contrast=1.15, sharpen=1.0, threshold_bg=True):
    """Grayscale + gentle contrast. Optionally push near-white to pure white."""
    im = Image.open(path).convert("RGB").convert("L")
    im = ImageOps.autocontrast(im, cutoff=0.5)
    im = ImageEnhance.Contrast(im).enhance(contrast)
    if sharpen != 1.0:
        im = ImageEnhance.Sharpness(im).enhance(sharpen)
    if threshold_bg:
        # anything brighter than 246 -> 255 so panels sit on white paper cleanly
        im = im.point(lambda v: 255 if v > 246 else v)
    im.save(out)
    return out


def main():
    n = 0

    # ── result figures: line art on white — mild contrast only ──────────
    for p in sorted(FIG.glob("fig_*.png")):
        bw(p, OUT / "fig_bw" / p.name, contrast=1.10, sharpen=1.05)
        n += 1
    print(f"  figures   → {len(list((OUT/'fig_bw').glob('*.png')))}")

    # ── UML diagrams: pure line art, no contrast boost ──────────────────
    for p in sorted(DIA.glob("*.png")):
        bw(p, OUT / "dia_bw" / p.name, contrast=1.0, sharpen=1.0)
        n += 1
    print(f"  diagrams  → {len(list((OUT/'dia_bw').glob('*.png')))}")

    # ── screenshots: dark UI → invert to a light printable panel ────────
    for p in sorted(SHOT.glob("*.jpg")):
        im = Image.open(p).convert("RGB").convert("L")
        im = ImageOps.autocontrast(im, cutoff=0.5)
        im = ImageEnhance.Brightness(im).enhance(1.10)
        im = ImageEnhance.Contrast(im).enhance(1.20)
        if im.width > 1500:
            im = im.resize((1500, round(im.height * 1500 / im.width)), Image.LANCZOS)
        im.save(OUT / "shot_bw" / (p.stem + ".jpg"), quality=88, optimize=True)
        n += 1
    print(f"  screenshots → {len(list((OUT/'shot_bw').glob('*.jpg')))}")
    print(f"total {n} assets written to {OUT}")


if __name__ == "__main__":
    main()
