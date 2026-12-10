"""
Build the demo photo corpus + an embedding index for the seeded store.

For every seeded complaint we need a real fingerprint (512-d CLIP embedding
+ 64-bit pHash) so that *duplicate detection and similarity ranking run on
real vectors* rather than being faked. This script:

  1. Normalises each downloaded civic photo to 1024x768 JPEG in
     assets/samples/<category>/
  2. Picks a representative photo per complaint deterministically
  3. Calls the running AI engine /v1/embed to obtain embeddings
  4. Writes assets/embeddings.json  {display_id: {embedding, phash, hash_hex}}

Usage:  python3 ml/scripts/build_demo_corpus.py
"""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from pathlib import Path

import numpy as np
import requests
from PIL import Image, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
SRC = Path("/home/user/image-search")
OUT = ROOT / "assets" / "samples"
AI = "http://127.0.0.1:8000"

MAP = {
    "pothole": ["pothole-on-indian-road-photo-1.jpg", "pothole-on-indian-road-photo-2.jpg"],
    "garbage": ["garbage-waste-pile-on-street-india-1.jpg", "garbage-waste-pile-on-street-india-2.jpg"],
    "water_leak": [
        "water-pipe-leakage-road-water-gushing-br-1.jpg",
        "water-pipe-leakage-road-water-gushing-br-2.jpg",
        "water-pipe-leakage-road-water-gushing-br-3.jpg",
        "water-pipe-leakage-road-water-gushing-br-4.png",
    ],
    "streetlight": [
        "broken-streetlight-pole-damaged-street-l-1.jpg",
        "broken-streetlight-pole-damaged-street-l-2.jpg",
        "broken-streetlight-pole-damaged-street-l-3.jpg",
        "broken-streetlight-pole-damaged-street-l-4.jpg",
    ],
    "drainage": [
        "blocked-drain-gutter-sewage-water-street-1.jpg",
        "blocked-drain-gutter-sewage-water-street-2.jpg",
        "blocked-drain-gutter-sewage-water-street-3.jpg",
        "blocked-drain-gutter-sewage-water-street-4.webp",
    ],
    "footpath": [
        "street-vendors-hawkers-encroachment-foot-1.jpg",
        "street-vendors-hawkers-encroachment-foot-2.jpg",
        "street-vendors-hawkers-encroachment-foot-3.jpg",
        "street-vendors-hawkers-encroachment-foot-4.jpg",
    ],
}


def normalise(src: Path, dst: Path):
    img = Image.open(src).convert("RGB")
    w, h = img.size
    scale = max(1024 / w, 768 / h)
    img = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    w, h = img.size
    left, top = (w - 1024) // 2, (h - 768) // 2
    img = img.crop((left, top, left + 1024, top + 768))
    dst.parent.mkdir(parents=True, exist_ok=True)
    img.save(dst, "JPEG", quality=86, optimize=True)
    return dst


def variants(img: Image.Image):
    """Deterministic photo variants used as 'different angles' of one defect."""
    yield "orig", img
    yield "bright", ImageEnhance.Brightness(img).enhance(1.18)
    yield "dark", ImageEnhance.Brightness(img).enhance(0.82)
    yield "blur", img.filter(ImageFilter.GaussianBlur(1.4))
    yield "crop", img.crop((60, 40, 1000, 748)).resize(img.size)


def embed(img: Image.Image) -> dict:
    import io

    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=88)
    r = requests.post(
        f"{AI}/v1/embed",
        json={"image_b64": __import__("base64").b64encode(buf.getvalue()).decode()},
        timeout=60,
    )
    r.raise_for_status()
    return r.json()


def main():
    store = json.load(open(ROOT / "server" / "data" / "store.json"))
    rows = store["complaints"]["rows"]
    rnd = random.Random(7)

    print("① normalising photo corpus…")
    per_cat: dict[str, list[Path]] = {}
    for cat, files in MAP.items():
        for i, f in enumerate(files):
            src = SRC / f
            if not src.exists():
                print("   missing", f)
                continue
            dst = OUT / cat / f"{cat}-{i+1:02d}.jpg"
            normalise(src, dst)
            per_cat.setdefault(cat, []).append(dst)
        print(f"   {cat:11s} → {len(per_cat.get(cat, []))} photos")

    print("② generating per-complaint image variants…")
    manifest, index = [], {}
    # Dedup demo groups: reports 2 apart in the same category are the same defect
    dup_pairs = {}
    by_cat = {}
    for r in rows:
        by_cat.setdefault(r["category_key"], []).append(r)
    for cat, group in by_cat.items():
        for i in range(0, len(group) - 2, 4):
            a, b = group[i], group[i + 2]
            dup_pairs[a["display_id"]] = b["display_id"]
            dup_pairs[b["display_id"]] = a["display_id"]

    for n, r in enumerate(rows):
        cat = r["category_key"]
        photos = per_cat.get(cat) or []
        if not photos:
            continue
        base = photos[n % len(photos)]
        img = Image.open(base)
        vname, vimg = list(variants(img))[n % 5]
        out = OUT / cat / f"{r['display_id']}-{vname}.jpg"
        vimg.save(out, "JPEG", quality=84, optimize=True)
        e = embed(vimg)
        index[r["display_id"]] = {
            "file": str(out.relative_to(ROOT)),
            "embedding": e["embedding"],
            "phash": e["phash"],
            "hash_hex": e["hash_hex"],
            "variant": vname,
        }
        manifest.append({"display_id": r["display_id"], "category": cat, "photo": str(out.relative_to(ROOT))})
        if n % 8 == 0:
            print(f"   embedded {n+1}/{len(rows)}")

    json.dump(index, open(ROOT / "assets" / "embeddings.json", "w"))
    json.dump(manifest, open(ROOT / "assets" / "manifest.json", "w"), indent=1)
    print(f"③ wrote {len(index)} embeddings → assets/embeddings.json")
    print(f"   duplicate demo pairs: {len(dup_pairs)//2}")


if __name__ == "__main__":
    sys.exit(main())
