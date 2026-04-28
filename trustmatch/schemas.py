"""Domain schemas for TrustMatch.

All dataclasses use type hints and string-Enum members so they round-trip
through JSON cleanly. `Advisor` and `Client` are frozen because they are
inputs to the matcher and should not mutate during a request. `MatchResult`
is mutable because explanations are filled in after ranking.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Literal


class TrustType(str, Enum):
    REVOCABLE = "revocable"
    IRREVOCABLE_GRANTOR = "irrevocable_grantor"
    IRREVOCABLE_NON_GRANTOR = "irrevocable_non_grantor"
    DAPT = "dapt"
    DYNASTY = "dynasty"
    ING = "ing"
    CRT = "crt"
    CLT = "clt"
    SPECIAL_NEEDS = "special_needs"


class Purpose(str, Enum):
    TAX_OPTIMIZATION = "tax_optimization"
    ASSET_PROTECTION = "asset_protection"
    ESTATE_PLANNING_HEIRS = "estate_planning_heirs"
    CHARITABLE_GIVING = "charitable_giving"
    DISTRIBUTION_CONTROL = "distribution_control"
    PRIVACY = "privacy"
    BUSINESS_SUCCESSION = "business_succession"


Role = Literal[
    "trust_attorney",
    "tax_advisor",
    "wealth_manager",
    "trust_officer",
    "estate_planner",
]

ClientSize = Literal["HNW", "VHNW", "UHNW"]
RiskLevel = Literal["conservative", "moderate", "aggressive"]
CommStyle = Literal["high_touch", "educational", "executive_summary", "collaborative"]
FeeStructure = Literal["hourly", "flat", "aum_pct", "retainer"]


@dataclass(frozen=True)
class Advisor:
    advisor_id: str
    name: str
    firm: str
    role: Role

    bar_jurisdictions: list[str]
    licensed_states: list[str]
    trust_types_handled: list[TrustType]
    minimum_aum_usd: int
    accepting_new_clients: bool

    primary_purposes: list[Purpose]
    asset_specializations: list[str]
    typical_client_size: ClientSize
    risk_orientation: RiskLevel
    communication_style: CommStyle

    philosophy: str
    representative_engagement: str

    years_experience: int
    headshot_url: str
    fee_structure: FeeStructure

    # "A bit about myself" — first-person voice that captures personality,
    # risk style, and how they communicate. Feeds into narrative-fit
    # embedding alongside philosophy + representative_engagement.
    personal_bio: str = ""


@dataclass(frozen=True)
class Client:
    client_id: str

    state_of_residence: str
    desired_trust_jurisdiction: str
    desired_trust_type: TrustType
    estimated_assets_usd: int

    primary_purpose: Purpose
    secondary_purposes: list[Purpose]
    asset_types: list[str]
    risk_tolerance: RiskLevel
    communication_preference: CommStyle

    situation: str
    priorities: str

    name: str = ""
    profession: str = ""
    label: str = ""  # short human-readable tag (sample clients only)


@dataclass
class MatchResult:
    advisor_id: str
    advisor_name: str
    overall_score: float

    eligibility_passed: bool
    structured_score: float
    narrative_score: float
    structured_breakdown: dict[str, float] = field(default_factory=dict)

    explanation: str | None = None
    friction: str | None = None


# ---------- JSON helpers ----------

def advisor_from_dict(d: dict) -> Advisor:
    return Advisor(
        advisor_id=d["advisor_id"],
        name=d["name"],
        firm=d["firm"],
        role=d["role"],
        bar_jurisdictions=list(d.get("bar_jurisdictions", [])),
        licensed_states=list(d.get("licensed_states", [])),
        trust_types_handled=[TrustType(t) for t in d["trust_types_handled"]],
        minimum_aum_usd=int(d["minimum_aum_usd"]),
        accepting_new_clients=bool(d["accepting_new_clients"]),
        primary_purposes=[Purpose(p) for p in d["primary_purposes"]],
        asset_specializations=list(d.get("asset_specializations", [])),
        typical_client_size=d["typical_client_size"],
        risk_orientation=d["risk_orientation"],
        communication_style=d["communication_style"],
        philosophy=d["philosophy"],
        representative_engagement=d["representative_engagement"],
        years_experience=int(d["years_experience"]),
        headshot_url=d.get("headshot_url", ""),
        fee_structure=d["fee_structure"],
        personal_bio=d.get("personal_bio", ""),
    )


def client_from_dict(d: dict) -> Client:
    return Client(
        client_id=d["client_id"],
        state_of_residence=d["state_of_residence"],
        desired_trust_jurisdiction=d["desired_trust_jurisdiction"],
        desired_trust_type=TrustType(d["desired_trust_type"]),
        estimated_assets_usd=int(d["estimated_assets_usd"]),
        primary_purpose=Purpose(d["primary_purpose"]),
        secondary_purposes=[Purpose(p) for p in d.get("secondary_purposes", [])],
        asset_types=list(d.get("asset_types", [])),
        risk_tolerance=d["risk_tolerance"],
        communication_preference=d["communication_preference"],
        situation=d["situation"],
        priorities=d["priorities"],
        name=d.get("name", ""),
        profession=d.get("profession", ""),
        label=d.get("label", ""),
    )
