"""Match orchestrator.

Order: hard filter → score eligible advisors → rank → take top K →
optionally fill in LLM explanations for top K only (cost control).

Both `match()` and `match_no_explain()` exist so the UI's weight-tuning
slider can re-rank instantly without re-running expensive LLM calls.
"""

from __future__ import annotations

from typing import Callable

from trustmatch.eligibility import eligibility_passes
from trustmatch.hybrid import WEIGHTS_OVERALL, hybrid_combine
from trustmatch.narrative import narrative_score
from trustmatch.schemas import Advisor, Client, MatchResult
from trustmatch.structured import WEIGHTS_STRUCTURED, structured_score

DEFAULT_TOP_K = 5

# Type alias: a function that takes (client, advisor) and returns a score.
NarrativeScorer = Callable[[Client, Advisor], float]


def match_no_explain(
    client: Client,
    advisors: list[Advisor],
    top_k: int = DEFAULT_TOP_K,
    structured_weights: dict[str, float] | None = None,
    overall_weights: dict[str, float] | None = None,
    narrative_scorer: NarrativeScorer = narrative_score,
) -> list[MatchResult]:
    """Return ranked matches without LLM explanations. Pure & fast."""
    sw = structured_weights or WEIGHTS_STRUCTURED
    ow = overall_weights or WEIGHTS_OVERALL

    eligible = [a for a in advisors if eligibility_passes(client, a)]

    scored: list[MatchResult] = []
    for a in eligible:
        _, breakdown = structured_score(client, a)
        s_score = sum(sw[k] * breakdown[k] for k in breakdown)
        n_score = narrative_scorer(client, a)
        overall = hybrid_combine(s_score, n_score, weights=ow)
        scored.append(
            MatchResult(
                advisor_id=a.advisor_id,
                advisor_name=a.name,
                overall_score=overall,
                eligibility_passed=True,
                structured_score=s_score,
                narrative_score=n_score,
                structured_breakdown=breakdown,
            )
        )

    scored.sort(key=lambda r: r.overall_score, reverse=True)
    return scored[:top_k]


def match(
    client: Client,
    advisors: list[Advisor],
    top_k: int = DEFAULT_TOP_K,
    structured_weights: dict[str, float] | None = None,
    overall_weights: dict[str, float] | None = None,
    explain: bool = True,
) -> list[MatchResult]:
    """Full pipeline: rank, then optionally generate LLM explanations for top K."""
    top = match_no_explain(
        client,
        advisors,
        top_k=top_k,
        structured_weights=structured_weights,
        overall_weights=overall_weights,
    )
    if not explain:
        return top

    # Lazy import so tests / non-LLM paths don't pay the import cost.
    from trustmatch.explain import explain_match

    advisor_by_id = {a.advisor_id: a for a in advisors}
    for r in top:
        try:
            r.explanation, r.friction = explain_match(client, advisor_by_id[r.advisor_id], r)
        except Exception:
            r.explanation = "Match generated based on structured fit signals."
            r.friction = None
    return top
