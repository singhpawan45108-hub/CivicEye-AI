"""
CivicEye AI — Engine A: Zero-shot CLIP civic classifier
=======================================================
Runs the CLIP ViT-B/32 image and text encoders through ONNX Runtime
(CPU). The six civic categories are described by an ensemble of prompt
templates; a prompt bank is embedded once at start-up and cached, so
per-request cost is one image forward pass + a 512-d cosine argmax.

This is the *real* inference path of the demonstrator: given a photo it
returns a category distribution, a calibrated confidence and the top-2
margin used by the "Unclassified" review gate (paper §IV-B).
"""
from __future__ import annotations

import itertools
import math
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image

from .clip_tokenizer import encode

MODELS = Path(__file__).resolve().parent.parent / "models"

# ── Prompt bank: 8 templates × 6 classes = 48 prompts ────────────────────────
CLASS_PROMPTS = {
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
        "a rectangular concrete gutter running along the edge of a road",
        "a covered drain with a missing slab beside a pavement",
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

# ── Confusable-pair policy ───────────────────────────────────────────────────
# Empirically characterised failure mode (see experiments/prompt_ablation.json):
# zero-shot CLIP cannot reliably separate "a drain full of water" from
# "a pipe leaking onto the road", because both are dominated by the same
# low-level evidence (grey water + wet pavement). Rather than hide the
# confusion, we detect it and hand it to a human with both candidate
# departments pre-attached. This is the *epistemic honesty* layer.
CONFUSABLE_PAIRS = [
    {"drainage", "water_leak"},
    {"pothole", "water_leak"},
    {"drainage", "garbage"},
]
CONFUSABLE_MARGIN = 0.12  # top-2 gap below which the pair is ambiguous

DEBUG_DUMP = False  # nosec - flipped on via env for debugging



class CLIPClassifier:
    """Zero-shot civic-issue classifier over the 6-category taxonomy."""

    def __init__(self, models_dir: Path = MODELS):
        t0 = time.perf_counter()
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 4
        opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        self.vision = ort.InferenceSession(
            str(models_dir / "vision_model.onnx"), opts, providers=["CPUExecutionProvider"]
        )
        self.text = ort.InferenceSession(
            str(models_dir / "text_model.onnx"), opts, providers=["CPUExecutionProvider"]
        )
        self.models_dir = models_dir
        self.classes = list(CLASS_PROMPTS.keys())
        self.temperature = 100.0  # CLIP logit scale
        self._prompt_bank = self._build_prompt_bank()
        self.load_ms = round((time.perf_counter() - t0) * 1000, 1)

    # ── preprocessing ────────────────────────────────────────────────────────
    @staticmethod
    def _preprocess(img: Image.Image) -> np.ndarray:
        """CLIP preprocessing: shortest side 224, centre crop, normalise."""
        img = img.convert("RGB")
        w, h = img.size
        scale = 224 / min(w, h)
        img = img.resize((max(224, round(w * scale)), max(224, round(h * scale))), Image.BICUBIC)
        w, h = img.size
        left, top = (w - 224) // 2, (h - 224) // 2
        img = img.crop((left, top, left + 224, top + 224))
        x = np.asarray(img, dtype=np.float32) / 255.0
        mean = np.array([0.48145466, 0.4578275, 0.40821073], dtype=np.float32)
        std = np.array([0.26862954, 0.26130258, 0.27577711], dtype=np.float32)
        x = (x - mean) / std
        return np.transpose(x, (2, 0, 1))[None, ...].astype(np.float32)

    # ── prompt bank ─────────────────────────────────────────────────────────
    def _build_prompt_bank(self) -> dict[str, np.ndarray]:
        """Embed every prompt once; return per-class mean text embedding."""
        bank = {}
        for cls, prompts in CLASS_PROMPTS.items():
            embs = []
            for p in prompts:
                ids = encode(p, self.models_dir)
                e = self.text.run(None, {"input_ids": ids})[0][0]
                embs.append(e / np.linalg.norm(e))
            mean = np.mean(embs, axis=0)
            bank[cls] = mean / np.linalg.norm(mean)
        return bank

    def embed_image(self, img: Image.Image) -> np.ndarray:
        x = self._preprocess(img)
        e = self.vision.run(None, {"pixel_values": x})[0][0]
        return (e / np.linalg.norm(e)).astype(np.float32)

    def embed_preprocessed(self, x: np.ndarray) -> np.ndarray:
        """Embed an already-preprocessed NCHW batch (avoids a second pass)."""
        e = self.vision.run(None, {"pixel_values": x})[0][0]
        return (e / np.linalg.norm(e)).astype(np.float32)

    # ── inference ───────────────────────────────────────────────────────────
    def classify(self, img: Image.Image, top_k: int = 3) -> dict:
        t0 = time.perf_counter()
        return self._classify_emb(self.embed_image(img), top_k, t0)

    def classify_preprocessed(self, x: np.ndarray, top_k: int = 3) -> dict:
        t0 = time.perf_counter()
        return self._classify_emb(self.embed_preprocessed(x), top_k, t0)

    def _classify_emb(self, emb: np.ndarray, top_k: int, t0: float) -> dict:
        keys = self.classes
        sims = np.array([float(emb @ self._prompt_bank[k]) for k in keys])
        logits = self.temperature * sims
        z = logits - logits.max()
        probs = np.exp(z) / np.exp(z).sum()

        order = np.argsort(probs)[::-1]
        ranking = [
            {"category": keys[i], "confidence": round(float(probs[i]), 4), "similarity": round(float(sims[i]), 4)}
            for i in order
        ]
        top = ranking[0]
        margin = top["confidence"] - ranking[1]["confidence"]

        # Review gate 1 — low absolute confidence or razor-thin margin
        needs_review = top["confidence"] < 0.30 or margin < 0.04

        # Review gate 2 — known confusable pair with an ambiguous margin
        confusable = None
        top2 = {ranking[0]["category"], ranking[1]["category"]}
        if margin < CONFUSABLE_MARGIN:
            for pair in CONFUSABLE_PAIRS:
                if top2 == pair:
                    confusable = sorted(pair)
                    needs_review = True
                    break

        return {
            "confusable_pair": confusable,
            "category": top["category"] if not needs_review else "unclassified",
            "confidence": round(float(probs[order[0]]), 4) if not needs_review else round(float(probs[order[0]]), 4),
            "margin": round(float(margin), 4),
            "ranking": ranking[:top_k],
            "needs_review": bool(needs_review),
            "model": "clip-vit-base-patch32/onnx",
            "latency_ms": round((time.perf_counter() - t0) * 1000, 1),
        }

    def embed_for_dedup(self, img: Image.Image) -> np.ndarray:
        """512-d L2-normalised image embedding used by the deduplicator."""
        return self.embed_image(img)
