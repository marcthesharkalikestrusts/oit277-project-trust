"""Tiny constructors so individual tests stay short and readable."""
from __future__ import annotations

from trustmatch.schemas import Advisor, Client, Purpose, TrustType


def make_advisor(**overrides) -> Advisor:
    base = dict(
        advisor_id="adv_test",
        name="Test Advisor",
        firm="Test Firm",
        role="trust_attorney",
        bar_jurisdictions=["SD"],
        licensed_states=["SD"],
        trust_types_handled=[TrustType.DAPT, TrustType.DYNASTY],
        minimum_aum_usd=5_000_000,
        accepting_new_clients=True,
        primary_purposes=[Purpose.ASSET_PROTECTION],
        asset_specializations=["concentrated_stock"],
        typical_client_size="VHNW",
        risk_orientation="moderate",
        communication_style="executive_summary",
        philosophy="Test philosophy.",
        representative_engagement="Test engagement.",
        years_experience=10,
        headshot_url="",
        fee_structure="hourly",
        personal_bio="",
    )
    base.update(overrides)
    return Advisor(**base)


def make_client(**overrides) -> Client:
    base = dict(
        client_id="client_test",
        state_of_residence="CA",
        desired_trust_jurisdiction="SD",
        desired_trust_type=TrustType.DAPT,
        estimated_assets_usd=10_000_000,
        primary_purpose=Purpose.ASSET_PROTECTION,
        secondary_purposes=[],
        asset_types=["concentrated_stock"],
        risk_tolerance="moderate",
        communication_preference="executive_summary",
        situation="Test situation.",
        priorities="Test priorities.",
        label="",
    )
    base.update(overrides)
    return Client(**base)
