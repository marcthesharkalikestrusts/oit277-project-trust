from trustmatch.schemas import Purpose
from trustmatch.structured import (
    COMM_ADJACENCY,
    PURPOSE_ADJACENCY,
    WEIGHTS_STRUCTURED,
    structured_score,
)
from tests._factories import make_advisor, make_client


def test_weights_sum_to_one():
    assert abs(sum(WEIGHTS_STRUCTURED.values()) - 1.0) < 1e-9


def test_purpose_adjacency_is_symmetric():
    for a, neighbors in PURPOSE_ADJACENCY.items():
        for b in neighbors:
            assert a in PURPOSE_ADJACENCY.get(b, set()), (
                f"{a.value} -> {b.value} but not the reverse"
            )


def test_comm_adjacency_is_symmetric():
    for a, neighbors in COMM_ADJACENCY.items():
        for b in neighbors:
            assert a in COMM_ADJACENCY.get(b, set()), f"{a} -> {b} but not the reverse"


def test_perfect_match_scores_one():
    advisor = make_advisor(
        primary_purposes=[Purpose.ASSET_PROTECTION],
        risk_orientation="moderate",
        communication_style="executive_summary",
        asset_specializations=["concentrated_stock"],
        typical_client_size="VHNW",
    )
    client = make_client(
        primary_purpose=Purpose.ASSET_PROTECTION,
        risk_tolerance="moderate",
        communication_preference="executive_summary",
        asset_types=["concentrated_stock"],
        estimated_assets_usd=40_000_000,  # VHNW tier
    )
    score, breakdown = structured_score(client, advisor)
    assert breakdown["primary_purpose"] == 1.0
    assert breakdown["risk_alignment"] == 1.0
    assert breakdown["communication"] == 1.0
    assert breakdown["asset_match"] == 1.0
    assert breakdown["client_size"] == 1.0
    assert abs(score - 1.0) < 1e-9


def test_worst_case_scores_zero_per_component():
    advisor = make_advisor(
        primary_purposes=[Purpose.CHARITABLE_GIVING],  # not adjacent to BUSINESS_SUCCESSION
        risk_orientation="conservative",
        communication_style="high_touch",
        asset_specializations=["real_estate"],
        typical_client_size="UHNW",
    )
    client = make_client(
        primary_purpose=Purpose.BUSINESS_SUCCESSION,
        secondary_purposes=[],
        risk_tolerance="aggressive",
        communication_preference="executive_summary",  # not adjacent to high_touch
        asset_types=["crypto"],
        estimated_assets_usd=3_000_000,  # HNW vs advisor UHNW = diff 2 -> 0.0
    )
    _, breakdown = structured_score(client, advisor)
    assert breakdown["primary_purpose"] == 0.0
    assert breakdown["risk_alignment"] == 0.0
    assert breakdown["communication"] == 0.0
    assert breakdown["asset_match"] == 0.0
    assert breakdown["client_size"] == 0.0


def test_secondary_purpose_bonus_caps_at_one():
    advisor = make_advisor(
        primary_purposes=[
            Purpose.ASSET_PROTECTION,
            Purpose.TAX_OPTIMIZATION,
            Purpose.ESTATE_PLANNING_HEIRS,
        ]
    )
    client = make_client(
        primary_purpose=Purpose.ASSET_PROTECTION,
        secondary_purposes=[Purpose.TAX_OPTIMIZATION, Purpose.ESTATE_PLANNING_HEIRS],
    )
    _, breakdown = structured_score(client, advisor)
    assert breakdown["primary_purpose"] == 1.0


def test_empty_client_assets_returns_neutral():
    advisor = make_advisor(asset_specializations=["real_estate"])
    client = make_client(asset_types=[])
    _, breakdown = structured_score(client, advisor)
    assert breakdown["asset_match"] == 0.5
