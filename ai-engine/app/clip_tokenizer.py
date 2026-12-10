"""
CivicEye AI — CLIP text tokenizer (byte-pair encoding)
=======================================================
A dependency-free port of OpenAI CLIP's BPE tokenizer. It reproduces
`clip.tokenize()` (context length 77, SOT/EOT tokens, whitespace and
case normalisation) so the ONNX text encoder can be driven without
pulling in torch or the `clip` package.

Reference: Radford et al., "Learning Transferable Visual Models From
Natural Language Supervision", ICML 2021.
"""
from __future__ import annotations

import gzip
import html
import re as _re

import regex as re  # Unicode property classes (\p{L}) as used by CLIP
from functools import lru_cache
from pathlib import Path

import numpy as np

CONTEXT_LENGTH = 77
SOT = 49406
EOT = 49407
BPE_RANKS_CACHE: dict[str, int] | None = None
VOCAB: dict[str, int] | None = None
BYTE_ENCODER: dict[str, str] | None = None


def _bytes_to_unicode() -> dict[int, str]:
    """CLIP's reversible byte ↔ unicode mapping."""
    bs = (
        list(range(ord("!"), ord("~") + 1))
        + list(range(ord("¡"), ord("¬") + 1))
        + list(range(ord("®"), ord("ÿ") + 1))
    )
    cs = bs[:]
    n = 0
    for b in range(2**8):
        if b not in bs:
            bs.append(b)
            cs.append(2**8 + n)
            n += 1
    return dict(zip(bs, [chr(c) for c in cs]))


def _get_pairs(word):
    pairs, prev = set(), word[0]
    for ch in word[1:]:
        pairs.add((prev, ch))
        prev = ch
    return pairs


def _load(models_dir: Path):
    global BPE_RANKS_CACHE, VOCAB, BYTE_ENCODER
    if VOCAB is not None:
        return
    import json

    with open(models_dir / "vocab.json", "r", encoding="utf-8") as f:
        VOCAB = json.load(f)
    merges = (models_dir / "merges.txt").read_text(encoding="utf-8").split("\n")
    merges = merges[1 : 49152 - 256 - 2 + 1]
    BPE_RANKS_CACHE = {tuple(m.split()): i for i, m in enumerate(merges)}
    BYTE_ENCODER = _bytes_to_unicode()


_ws = re.compile(r"""'s|'t|'re|'ve|'m|'ll|'d|[\p{L}]+|[\p{N}]|[^\s\p{L}\p{N}]+""", re.IGNORECASE)


@lru_cache(maxsize=8192)
def _bpe(token: str) -> str:
    if not token.endswith("</w>"):
        token = token + "</w>"
    word = tuple(token[:-1]) + (token[-1] + "</w>",)
    pairs = _get_pairs(word)
    if not pairs:
        return token + "</w>"
    while True:
        bigram = min(pairs, key=lambda p: BPE_RANKS_CACHE.get(p, float("inf")))
        if bigram not in BPE_RANKS_CACHE:
            break
        first, second = bigram
        new_word, i = [], 0
        while i < len(word):
            try:
                j = word.index(first, i)
            except ValueError:
                new_word.extend(word[i:])
                break
            new_word.extend(word[i:j])
            i = j
            if word[i] == first and i < len(word) - 1 and word[i + 1] == second:
                new_word.append(first + second)
                i += 2
            else:
                new_word.append(word[i])
                i += 1
        word = tuple(new_word)
        if len(word) == 1:
            break
        pairs = _get_pairs(word)
    return " ".join(word)


def _clean(text: str) -> str:
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def encode(text: str, models_dir: Path, context_length: int = CONTEXT_LENGTH) -> np.ndarray:
    """Tokenise `text` exactly as clip.tokenize(text) would."""
    _load(models_dir)
    tokens = [SOT]
    for token in _ws.findall(_clean(text).lower()):
        if not token:
            continue
        token = "".join(BYTE_ENCODER[b] for b in token.encode("utf-8"))
        tokens.extend(VOCAB[t] for t in _bpe(token).split(" "))
    tokens = tokens[: context_length - 1]
    tokens.append(EOT)
    pad = context_length - len(tokens)
    tokens.extend([0] * pad)
    return np.array(tokens, dtype=np.int64)[None, :]
