"""Disk I/O for advisor/client JSON and the embedding cache."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

from trustmatch.schemas import (
    Advisor,
    Client,
    advisor_from_dict,
    client_from_dict,
)

_PKG_DIR = Path(__file__).resolve().parent
_REPO_ROOT = _PKG_DIR.parent
DATA_DIR = _REPO_ROOT / "data"

ADVISORS_PATH = DATA_DIR / "advisors.json"
SAMPLE_CLIENTS_PATH = DATA_DIR / "sample_clients.json"
EMBEDDINGS_CACHE_PATH = DATA_DIR / "embeddings_cache.json"


def text_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def load_advisors(path: Path = ADVISORS_PATH) -> list[Advisor]:
    with open(path, "r", encoding="utf-8") as f:
        raw = json.load(f)
    return [advisor_from_dict(a) for a in raw]


def load_sample_clients(path: Path = SAMPLE_CLIENTS_PATH) -> list[Client]:
    with open(path, "r", encoding="utf-8") as f:
        raw = json.load(f)
    return [client_from_dict(c) for c in raw]


def load_embeddings_cache(path: Path = EMBEDDINGS_CACHE_PATH) -> dict[str, list[float]]:
    if not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_embeddings_cache(
    cache: dict[str, list[float]], path: Path = EMBEDDINGS_CACHE_PATH
) -> None:
    os.makedirs(path.parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(cache, f)
