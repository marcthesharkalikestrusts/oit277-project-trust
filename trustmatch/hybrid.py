"""Hybrid combination of structured + narrative scores.

Structured-heavy: in trust services, two clients with similar prose can
have radically different jurisdictional/trust-type needs that the structured
layer captures cleanly. Narrative remains a meaningful 35% because it
captures things categorical fields cannot — communication preferences,
complexity tolerance, family dynamics.
"""

from __future__ import annotations

WEIGHTS_OVERALL: dict[str, float] = {
    "structured": 0.65,
    "narrative":  0.35,
}


def hybrid_combine(
    structured_score: float,
    narrative_score: float,
    weights: dict[str, float] | None = None,
) -> float:
    w = weights or WEIGHTS_OVERALL
    return w["structured"] * structured_score + w["narrative"] * narrative_score
