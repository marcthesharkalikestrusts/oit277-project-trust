"""End-to-end matcher test on the real synthetic dataset.

We stub the narrative scorer to a deterministic constant so the test does
not require an OpenAI key. The structured + eligibility layers are still
exercised against real data.
"""

from __future__ import annotations

from trustmatch.data_io import load_advisors, load_sample_clients
from trustmatch.engine import match_no_explain
from trustmatch.hybrid import WEIGHTS_OVERALL, hybrid_combine
from trustmatch.schemas import Advisor, Client


def _stub_narrative(_c: Client, _a: Advisor) -> float:
    return 0.5


def test_each_sample_client_returns_3_to_5_eligible_results():
    advisors = load_advisors()
    clients = load_sample_clients()

    for c in clients:
        results = match_no_explain(c, advisors, narrative_scorer=_stub_narrative)
        assert 3 <= len(results) <= 5, (
            f"client {c.client_id} returned {len(results)} matches"
        )
        for r in results:
            assert r.eligibility_passed
        # ranked descending
        scores = [r.overall_score for r in results]
        assert scores == sorted(scores, reverse=True)


def test_hybrid_weights_sum_to_one():
    assert abs(sum(WEIGHTS_OVERALL.values()) - 1.0) < 1e-9


def test_hybrid_combine_endpoints():
    assert hybrid_combine(0.0, 0.0) == 0.0
    assert abs(hybrid_combine(1.0, 1.0) - 1.0) < 1e-9
    # Structured-heavy: structured=1, narrative=0 should be 0.65
    assert abs(hybrid_combine(1.0, 0.0) - 0.65) < 1e-9
