"""Structured (categorical/numeric) fit scoring.

Five components, each in [0, 1]; final score is a weighted sum. Weights and
adjacency maps live at module top so they read like config — the design
philosophy of this prototype is interpretability over black-box optimization.
"""

from __future__ import annotations

from trustmatch.schemas import Advisor, Client, ClientSize, CommStyle, Purpose, RiskLevel

# Weights — tunable. Sum to 1.0.
WEIGHTS_STRUCTURED: dict[str, float] = {
    "primary_purpose":   0.35,  # the dominant fit signal
    "risk_alignment":    0.20,
    "communication":     0.15,
    "asset_match":       0.15,
    "client_size":       0.15,
}


# Symmetric adjacency between purposes. If a client's primary purpose is
# adjacent to one the advisor handles, we score 0.5 instead of 1.0 / 0.0.
_PURPOSE_ADJACENCY_PAIRS: list[tuple[Purpose, Purpose]] = [
    (Purpose.TAX_OPTIMIZATION, Purpose.ASSET_PROTECTION),
    (Purpose.TAX_OPTIMIZATION, Purpose.CHARITABLE_GIVING),
    (Purpose.TAX_OPTIMIZATION, Purpose.BUSINESS_SUCCESSION),
    (Purpose.ASSET_PROTECTION, Purpose.PRIVACY),
    (Purpose.ESTATE_PLANNING_HEIRS, Purpose.DISTRIBUTION_CONTROL),
    (Purpose.ESTATE_PLANNING_HEIRS, Purpose.BUSINESS_SUCCESSION),
    (Purpose.DISTRIBUTION_CONTROL, Purpose.PRIVACY),
]


def _build_symmetric(pairs: list[tuple[Purpose, Purpose]]) -> dict[Purpose, set[Purpose]]:
    out: dict[Purpose, set[Purpose]] = {p: set() for p in Purpose}
    for a, b in pairs:
        out[a].add(b)
        out[b].add(a)
    return out


PURPOSE_ADJACENCY: dict[Purpose, set[Purpose]] = _build_symmetric(_PURPOSE_ADJACENCY_PAIRS)


# Symmetric adjacency between communication styles.
COMM_ADJACENCY: dict[CommStyle, set[CommStyle]] = {
    "high_touch": {"educational", "collaborative"},
    "educational": {"high_touch", "collaborative"},
    "collaborative": {"educational", "executive_summary", "high_touch"},
    "executive_summary": {"collaborative"},
}


_RISK_ORDINAL: dict[RiskLevel, int] = {
    "conservative": 0,
    "moderate": 1,
    "aggressive": 2,
}


def _client_size_tier(assets_usd: int) -> str:
    if assets_usd >= 100_000_000:
        return "UHNW"
    if assets_usd >= 25_000_000:
        return "VHNW"
    if assets_usd >= 5_000_000:
        return "HNW"
    return "MASS_AFFLUENT"


_SIZE_ORDER = ["MASS_AFFLUENT", "HNW", "VHNW", "UHNW"]


def _size_score(client_assets_usd: int, advisor_size: ClientSize) -> float:
    client_tier = _client_size_tier(client_assets_usd)
    if client_tier == advisor_size:
        return 1.0
    try:
        diff = abs(_SIZE_ORDER.index(client_tier) - _SIZE_ORDER.index(advisor_size))
    except ValueError:
        return 0.0
    if diff == 1:
        return 0.5
    return 0.0


def _purpose_component(client: Client, advisor: Advisor) -> float:
    advisor_purposes = set(advisor.primary_purposes)
    primary = client.primary_purpose

    if primary in advisor_purposes:
        base = 1.0
    elif any(adj in advisor_purposes for adj in PURPOSE_ADJACENCY.get(primary, set())):
        base = 0.5
    else:
        base = 0.0

    # +0.2 per matched secondary purpose, capped at 1.0
    bonus = 0.2 * sum(1 for s in client.secondary_purposes if s in advisor_purposes)
    return min(1.0, base + bonus)


def _risk_component(client_risk: RiskLevel, advisor_risk: RiskLevel) -> float:
    return 1.0 - abs(_RISK_ORDINAL[client_risk] - _RISK_ORDINAL[advisor_risk]) / 2.0


def _communication_component(client_pref: CommStyle, advisor_style: CommStyle) -> float:
    if client_pref == advisor_style:
        return 1.0
    if advisor_style in COMM_ADJACENCY.get(client_pref, set()):
        return 0.5
    return 0.0


def _asset_match_component(
    client_assets: list[str], advisor_specs: list[str]
) -> float:
    if not client_assets:
        return 0.5  # neutral when client has not specified
    a, b = set(client_assets), set(advisor_specs)
    union = a | b
    if not union:
        return 0.5
    return len(a & b) / len(union)


def structured_score(
    client: Client, advisor: Advisor
) -> tuple[float, dict[str, float]]:
    breakdown = {
        "primary_purpose": _purpose_component(client, advisor),
        "risk_alignment": _risk_component(client.risk_tolerance, advisor.risk_orientation),
        "communication": _communication_component(
            client.communication_preference, advisor.communication_style
        ),
        "asset_match": _asset_match_component(
            client.asset_types, advisor.asset_specializations
        ),
        "client_size": _size_score(client.estimated_assets_usd, advisor.typical_client_size),
    }
    total = sum(WEIGHTS_STRUCTURED[k] * breakdown[k] for k in breakdown)
    return (total, breakdown)
