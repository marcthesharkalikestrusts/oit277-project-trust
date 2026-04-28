"""Human-readable display labels for enum-typed fields.

Internal code keeps using the snake_case enum values; the UI maps through
these dictionaries before showing anything to a user.
"""

from __future__ import annotations

from trustmatch.schemas import Purpose, TrustType

PURPOSE_LABELS: dict[str, str] = {
    Purpose.TAX_OPTIMIZATION.value: "Tax optimization",
    Purpose.ASSET_PROTECTION.value: "Protecting assets from creditors / litigation",
    Purpose.ESTATE_PLANNING_HEIRS.value: "Passing wealth to my heirs",
    Purpose.CHARITABLE_GIVING.value: "Charitable giving",
    Purpose.DISTRIBUTION_CONTROL.value: "Controlling how and when beneficiaries receive",
    Purpose.PRIVACY.value: "Privacy and discretion",
    Purpose.BUSINESS_SUCCESSION.value: "Business succession",
}

TRUST_TYPE_LABELS: dict[str, str] = {
    TrustType.REVOCABLE.value: "Revocable trust — flexible, common for everyday estate planning",
    TrustType.IRREVOCABLE_GRANTOR.value: "Irrevocable grantor trust",
    TrustType.IRREVOCABLE_NON_GRANTOR.value: "Irrevocable non-grantor trust",
    TrustType.DAPT.value: "Domestic Asset Protection Trust (DAPT)",
    TrustType.DYNASTY.value: "Dynasty trust — multi-generational wealth transfer",
    TrustType.ING.value: "Incomplete Non-Grantor (ING) trust",
    TrustType.CRT.value: "Charitable Remainder Trust (CRT)",
    TrustType.CLT.value: "Charitable Lead Trust (CLT)",
    TrustType.SPECIAL_NEEDS.value: "Special Needs Trust",
}

ASSET_LABELS: dict[str, str] = {
    "diversified_equities": "Public stocks / mutual funds / ETFs",
    "concentrated_stock": "Concentrated single-stock position",
    "private_business": "Private business interests",
    "real_estate": "Real estate",
    "private_credit": "Private credit / debt",
    "crypto": "Cryptocurrency / digital assets",
    "art": "Art and collectibles",
}

RISK_LABELS: dict[str, str] = {
    "conservative": "Conservative — preserve what I have, minimize surprises",
    "moderate":     "Balanced — steady growth with measured risk",
    "aggressive":   "Aggressive — willing to take real risk for upside",
}

COMM_LABELS: dict[str, str] = {
    "high_touch":         "High-touch — frequent contact, advisor as a steady presence",
    "educational":        "Educational — I want to understand the choices",
    "executive_summary":  "Executive summary — give me decisions and outcomes",
    "collaborative":      "Collaborative — back-and-forth problem-solving",
}

ROLE_LABELS: dict[str, str] = {
    "trust_attorney":  "Trust attorney",
    "tax_advisor":     "Tax advisor",
    "wealth_manager":  "Wealth manager",
    "trust_officer":   "Trust officer",
    "estate_planner":  "Estate planner",
}

FEE_LABELS: dict[str, str] = {
    "hourly":   "Hourly",
    "flat":     "Flat fee",
    "aum_pct":  "% of assets under management",
    "retainer": "Retainer",
}


def label(map_: dict[str, str], key: str) -> str:
    return map_.get(key, key.replace("_", " ").title())
