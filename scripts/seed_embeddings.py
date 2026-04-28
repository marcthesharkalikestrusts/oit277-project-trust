"""Pre-compute and persist advisor narrative embeddings.

Idempotent: a re-run only embeds advisors whose text has changed.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Allow running as a plain script from the repo root
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

from trustmatch.data_io import (
    load_advisors,
    load_embeddings_cache,
    save_embeddings_cache,
    text_hash,
)
from trustmatch.narrative import EMBEDDING_DIM, advisor_text, embed_texts


def main() -> int:
    load_dotenv()
    advisors = load_advisors()
    cache = load_embeddings_cache()

    pending: list[tuple[str, str]] = []  # (key, text)
    for a in advisors:
        text = advisor_text(a)
        key = text_hash(text)
        if key not in cache:
            pending.append((key, text))

    if not pending:
        print(f"All {len(advisors)} advisors already embedded; cache is up to date.")
        return 0

    print(f"Embedding {len(pending)} advisor narratives ({EMBEDDING_DIM}-dim)...")
    vectors = embed_texts([t for _, t in pending])
    if vectors is None:
        print("ERROR: OPENAI_API_KEY not set or openai SDK not installed.")
        print("Set OPENAI_API_KEY in .env and re-run.")
        return 1

    for (key, _), vec in zip(pending, vectors):
        cache[key] = vec

    save_embeddings_cache(cache)
    print(f"Saved {len(cache)} embeddings.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
