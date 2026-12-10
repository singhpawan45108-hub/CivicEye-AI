"""
CivicEye AI Engine — HTTP service
=================================
Stateless FastAPI micro-service exposing the three-task pipeline.

    POST /v1/analyze     image + lat/lng + candidates  →  full AI assessment
    POST /v1/embed       image                          →  512-d embedding + pHash
    GET  /v1/health      ↔ model status & latency

Zero external services: ONNX Runtime (CPU) + numpy + Pillow only.
"""
from __future__ import annotations

import base64
import binascii
import io
import logging
import os
import time
from pathlib import Path

import numpy as np
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
from pydantic import BaseModel, Field

from .classifier import CLIPClassifier
from .dedup import Deduplicator, phash as compute_phash, quick_fingerprint
from .priority import compute_priority

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("civiceye.ai")

app = FastAPI(
    title="CivicEye AI Engine",
    version="2.0.0",
    description="Zero-shot civic issue classification, visual-geospatial deduplication and priority scoring.",
)
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)

CLASSIFIER: CLIPClassifier | None = None
DEDUP = Deduplicator()
STARTED_AT = time.time()


@app.on_event("startup")
def _load():
    global CLASSIFIER
    log.info("loading CLIP ViT-B/32 ONNX models…")
    CLASSIFIER = CLIPClassifier()
    log.info("models ready in %.1f ms", CLASSIFIER.load_ms)


def _decode(b64: str) -> Image.Image:
    try:
        if "," in b64[:64]:
            b64 = b64.split(",", 1)[1]
        raw = base64.b64decode(b64)
        return Image.open(io.BytesIO(raw)).convert("RGB")
    except (binascii.Error, ValueError, OSError) as e:
        raise HTTPException(400, f"invalid image payload: {e}")


class Candidate(BaseModel):
    id: int | str
    display_id: str | None = None
    lat: float
    lng: float
    category: str
    embedding: list[float]
    phash: int | str  # 64-bit hash; hex string avoids JS 2^53 precision loss


class AnalyzeRequest(BaseModel):
    image_b64: str = Field(..., description="Base64 JPEG/PNG, optional data-URI prefix")
    lat: float = Field(..., ge=-90, le=90)
    lng: float = Field(..., ge=-180, le=180)
    candidates: list[Candidate] = Field(default_factory=list)
    nearby_count: int = 0
    description: str | None = None


class EmbedRequest(BaseModel):
    image_b64: str


@app.get("/v1/health")
def health():
    return {
        "status": "ok" if CLASSIFIER else "loading",
        "model": "clip-vit-base-patch32-onnx",
        "load_ms": getattr(CLASSIFIER, "load_ms", None),
        "uptime_s": round(time.time() - STARTED_AT, 1),
        "ort_version": __import__("onnxruntime").__version__,
    }


@app.post("/v1/embed")
def embed(req: EmbedRequest):
    if not CLASSIFIER:
        raise HTTPException(503, "model loading")
    img = _decode(req.image_b64)
    fp = quick_fingerprint(img, CLASSIFIER)
    return {
        "embedding": fp["embedding"].tolist(),
        "phash": fp["phash"],
        "hash_hex": fp["hash_hex"],
        "latency_ms": None,
    }


@app.post("/v1/analyze")
def analyze(req: AnalyzeRequest):
    if not CLASSIFIER:
        raise HTTPException(503, "model loading")
    t0 = time.perf_counter()
    img = _decode(req.image_b64)

    # Single vision pass: preprocessing is shared by classification and dedup
    x = CLASSIFIER._preprocess(img)
    emb = CLASSIFIER.embed_preprocessed(x)

    # Task 1 — classification
    cls = CLASSIFIER._classify_emb(emb, 3, t0)

    # Dedup fingerprint (reuses `emb`; pHash is a 32x32 greyscale DCT — sub-ms)
    h = compute_phash(img)
    fp = {"embedding": emb, "phash": h, "hash_hex": format(h, "016x")}

    # Task 2 — duplicate detection
    dedup = DEDUP.find_duplicates(
        {
            "embedding": fp["embedding"],
            "phash": fp["phash"],
            "lat": req.lat,
            "lng": req.lng,
            "category": cls["category"],
        },
        [
            {
                "id": c.id,
                "display_id": c.display_id,
                "lat": c.lat,
                "lng": c.lng,
                "category": c.category,
                "embedding": np.asarray(c.embedding, dtype=np.float32),
                "phash": int(c.phash, 16) if isinstance(c.phash, str) else int(c.phash),
            }
            for c in req.candidates
        ],
    )

    # Task 3 — priority + routing
    pri = compute_priority(
        category=cls["category"],
        confidence=cls["confidence"],
        nearby_count=req.nearby_count,
        is_duplicate=dedup["is_duplicate"],
    )

    total_ms = round((time.perf_counter() - t0) * 1000, 1)
    log.info(
        "analyze category=%s conf=%.3f dup=%s priority=%.1f latency=%sms",
        cls["category"], cls["confidence"], dedup["is_duplicate"], pri.score, total_ms,
    )
    return {
        "classification": cls,
        "deduplication": dedup,
        "priority": pri.to_dict(),
        "fingerprint": {"phash": fp["phash"], "hash_hex": fp["hash_hex"], "dim": int(fp["embedding"].shape[0])},
        "embedding": fp["embedding"].tolist(),
        "image_meta": {"width": img.width, "height": img.height},
        "total_latency_ms": total_ms,
    }


if __name__ == "__main__":
    uvicorn.run(
        app,
        host=os.getenv("AI_HOST", "0.0.0.0"),
        port=int(os.getenv("AI_PORT", "8000")),
        log_level="warning",
    )
