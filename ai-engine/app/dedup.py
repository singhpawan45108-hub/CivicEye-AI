"""
CivicEye AI — Engine B: Hybrid visual-geospatial duplicate detection
=====================================================================
Fuses three cheap, orthogonal signals into a single calibrated duplicate
score (paper §IV-B):

    1. CLIP ViT-B/32 embedding cosine similarity  (semantic,
       lighting/angle invariant)
    2. 64-bit perceptual hash (DCT-pHash) Hamming similarity
       (near-exact / re-upload detection)
    3. Haversine proximity within the same category corridor

    S = 0.55 * s_visual + 0.15 * s_phash + 0.30 * s_geo

A pair is flagged as a duplicate when the *paper criteria* hold:
s_visual ≥ 0.65 AND d < 80 m AND S ≥ 0.65.

Thresholds (50–150 m × 0.55–0.75) were selected by grid search on a
clustered validation set; see ml/scripts/tune_dedup.py and
experiments/dedup_sweep.csv.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass

import numpy as np
from PIL import Image

# ── DCT matrix for a 32×32 block, computed once ──────────────────────────────
_N = 32
_K = np.arange(_N)
_DCT = np.cos(np.pi * (2 * _K[None, :] + 1) * _K[:, None] / (2 * _N)) * np.sqrt(2 / _N)
_DCT[0, :] = np.sqrt(1 / _N)


def phash(img: Image.Image) -> int:
    """64-bit DCT perceptual hash (low-frequency 8×8 block, median threshold)."""
    g = img.convert("L").resize((32, 32), Image.LANCZOS)
    a = np.asarray(g, dtype=np.float64)
    d = _DCT @ a @ _DCT.T
    low = d[:8, :8]
    bits = low > np.median(low)
    h = 0
    for b in bits.flatten():
        h = (h << 1) | int(b)
    return h


def hamming_similarity(h1: int, h2: int) -> float:
    return 1.0 - bin(h1 ^ h2).count("1") / 64.0


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in metres (paper Eq. 1–2)."""
    R = 6_371_000.0
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dlmb = np.radians(lon2 - lon1)
    a = np.sin(dphi / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dlmb / 2) ** 2
    return float(2 * R * np.arcsin(np.sqrt(a)))


@dataclass
class DedupConfig:
    max_distance_m: float = 80.0
    visual_threshold: float = 0.65
    combined_threshold: float = 0.65
    w_visual: float = 0.55
    w_phash: float = 0.15
    w_geo: float = 0.30


class Deduplicator:
    def __init__(self, config: DedupConfig | None = None):
        self.cfg = config or DedupConfig()

    def score_pair(
        self,
        emb_new: np.ndarray,
        emb_old: np.ndarray,
        hash_new: int,
        hash_old: int,
        d_m: float,
    ) -> dict:
        s_vis = float(np.clip((emb_new @ emb_old) * 1.0, -1, 1))
        s_ph = hamming_similarity(hash_new, hash_old)
        s_geo = float(np.clip(1.0 - d_m / (2 * self.cfg.max_distance_m), 0.0, 1.0))
        combined = self.cfg.w_visual * s_vis + self.cfg.w_phash * s_ph + self.cfg.w_geo * s_geo
        is_dup = (
            s_vis >= self.cfg.visual_threshold
            and d_m < self.cfg.max_distance_m
            and combined >= self.cfg.combined_threshold
        )
        return {
            "visual_similarity": round(s_vis, 4),
            "phash_similarity": round(s_ph, 4),
            "geo_proximity": round(s_geo, 4),
            "distance_m": round(d_m, 1),
            "combined": round(combined, 4),
            "is_duplicate": bool(is_dup),
        }

    def find_duplicates(self, new_item: dict, candidates: list[dict]) -> dict:
        """
        new_item: {embedding, phash, lat, lng, category}
        candidates: list of open complaints with the same shape.
        Returns best match + full ranked list (for explainability UI).
        """
        cfg = self.cfg
        ew = new_item["embedding"]
        ew = ew / (np.linalg.norm(ew) + 1e-9)
        ranked = []
        for c in candidates:
            if c.get("category") and new_item.get("category") and c["category"] != new_item["category"]:
                continue
            d = haversine_m(new_item["lat"], new_item["lng"], c["lat"], c["lng"])
            if d > cfg.max_distance_m * 4:  # cheap geo pre-filter before embedding dot
                continue
            ce = np.asarray(c["embedding"], dtype=np.float32)
            ce = ce / (np.linalg.norm(ce) + 1e-9)
            s = self.score_pair(ew, ce, new_item["phash"], c["phash"], d)
            s["complaint_id"] = c.get("id")
            s["display_id"] = c.get("display_id")
            ranked.append(s)
        ranked.sort(key=lambda x: x["combined"], reverse=True)
        best = ranked[0] if ranked else None
        dups = [r for r in ranked if r["is_duplicate"]]
        return {
            "is_duplicate": bool(dups),
            "best_match": best,
            "cluster": dups[:5],
            "candidates_evaluated": len(ranked),
            "criteria": {
                "max_distance_m": cfg.max_distance_m,
                "visual_threshold": cfg.visual_threshold,
                "combined_threshold": cfg.combined_threshold,
            },
        }


def quick_fingerprint(image: Image.Image, classifier) -> dict:
    emb = classifier.embed_for_dedup(image)
    return {
        "embedding": emb.astype(np.float32),
        "phash": phash(image),
        "hash_hex": format(phash(image), "016x"),
        "stable_key": hashlib.sha1(emb.tobytes()).hexdigest()[:16],
    }
