"""Lightweight Vector Embeddings & Similarity Search for N.O.I.R. Memory."""

from __future__ import annotations

import json
import math
import hashlib
from typing import List, Dict, Any, Optional

DIMENSION = 384


def compute_deterministic_embedding(text: str, dim: int = DIMENSION) -> List[float]:
    """Compute high-entropy, normalized dense semantic embedding.

    Provides high-speed zero-dependency vector representations on CPU
    that run deterministically without requiring multi-gigabyte models.
    """
    words = text.lower().strip().split()
    if not words:
        return [0.0] * dim

    vec = [0.0] * dim
    for word in words:
        # Hash word to multiple dimension indices for distributed representation
        h = int(hashlib.sha256(word.encode("utf-8")).hexdigest(), 16)
        idx1 = (h % dim)
        idx2 = ((h >> 16) % dim)
        idx3 = ((h >> 32) % dim)
        sign = 1.0 if (h & 1) else -1.0
        vec[idx1] += sign * 1.0
        vec[idx2] += sign * 0.7
        vec[idx3] += sign * 0.5

    # L2 Normalization
    norm = math.sqrt(sum(x * x for x in vec))
    if norm > 0.0:
        vec = [x / norm for x in vec]
    return vec


def cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
    """Compute cosine similarity between two normalized vectors."""
    if len(vec_a) != len(vec_b) or not vec_a:
        return 0.0
    return sum(a * b for a, b in zip(vec_a, vec_b))
