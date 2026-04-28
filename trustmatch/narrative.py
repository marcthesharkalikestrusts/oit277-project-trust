"""Narrative (embedding) similarity layer.

We embed advisor philosophy + representative engagement once at seed time,
and the client situation + priorities on the fly. Cosine similarity on the
resulting vectors becomes the narrative_score in [0, 1].

The cache is keyed by a hash of the input text so the seed script and the
runtime stay in sync without coordination. If embeddings cannot be computed
(no API key, network failure), we fall back to a deterministic 0.5 — neutral,
so structured fit decides the ranking.
"""

from __future__ import annotations

import os
from typing import Iterable

import numpy as np

from trustmatch.data_io import (
    load_embeddings_cache,
    save_embeddings_cache,
    text_hash,
)
from trustmatch.schemas import Advisor, Client

EMBEDDING_MODEL = "text-embedding-3-small"
EMBEDDING_DIM = 1536

_session_cache: dict[str, list[float]] | None = None


def _get_cache() -> dict[str, list[float]]:
    global _session_cache
    if _session_cache is None:
        _session_cache = load_embeddings_cache()
    return _session_cache


def reset_cache() -> None:
    """For tests / scripts that need a fresh load from disk."""
    global _session_cache
    _session_cache = None


def advisor_text(advisor: Advisor) -> str:
    parts = [advisor.philosophy, advisor.representative_engagement]
    if advisor.personal_bio:
        # Lead with the first-person bio so personality signals weight strongly
        # in the embedding.
        parts.insert(0, advisor.personal_bio)
    return "\n\n".join(p for p in parts if p)


def client_text(client: Client) -> str:
    return f"{client.situation}\n\n{client.priorities}"


def _openai_client():
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return None
    try:
        from openai import OpenAI
    except ImportError:
        return None
    return OpenAI(api_key=api_key)


def embed_texts(texts: list[str]) -> list[list[float]] | None:
    """Batch-embed. Returns None if no API client is available."""
    client = _openai_client()
    if client is None:
        return None
    resp = client.embeddings.create(model=EMBEDDING_MODEL, input=texts)
    return [d.embedding for d in resp.data]


def get_or_compute_embedding(text: str, persist: bool = False) -> list[float] | None:
    cache = _get_cache()
    key = text_hash(text)
    if key in cache:
        return cache[key]

    result = embed_texts([text])
    if result is None:
        return None
    vec = result[0]
    cache[key] = vec
    if persist:
        save_embeddings_cache(cache)
    return vec


def cosine_sim(a: Iterable[float], b: Iterable[float]) -> float:
    av = np.asarray(list(a), dtype=np.float32)
    bv = np.asarray(list(b), dtype=np.float32)
    denom = float(np.linalg.norm(av) * np.linalg.norm(bv))
    if denom == 0.0:
        return 0.0
    raw = float(np.dot(av, bv) / denom)
    # text-embedding-3-small returns unit-norm vectors; cosine is in [-1, 1]
    # but in practice text similarities sit in [0.0, 1.0] — clamp negatives.
    return max(0.0, min(1.0, raw))


def narrative_score(client: Client, advisor: Advisor) -> float:
    a_vec = get_or_compute_embedding(advisor_text(advisor))
    c_vec = get_or_compute_embedding(client_text(client))
    if a_vec is None or c_vec is None:
        return 0.5  # neutral fallback when embeddings are unavailable
    return cosine_sim(a_vec, c_vec)
