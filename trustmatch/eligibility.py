"""Hard eligibility filtering.

The advisor must pass *every* gate. We return both a boolean and the list
of failed gates so the analytics view can show a filter funnel and the
explanation layer can talk about *why* an advisor was kept.
"""

from __future__ import annotations

from trustmatch.schemas import Advisor, Client

ATTORNEY_ROLES = {"trust_attorney"}


def eligibility_check(client: Client, advisor: Advisor) -> tuple[bool, list[str]]:
    reasons_failed: list[str] = []

    if client.desired_trust_type not in advisor.trust_types_handled:
        reasons_failed.append("trust_type_not_handled")

    if advisor.role in ATTORNEY_ROLES:
        if client.desired_trust_jurisdiction not in advisor.bar_jurisdictions:
            reasons_failed.append("attorney_not_admitted_in_jurisdiction")
    else:
        if client.desired_trust_jurisdiction not in advisor.licensed_states:
            reasons_failed.append("not_licensed_in_jurisdiction")

    if client.estimated_assets_usd < advisor.minimum_aum_usd:
        reasons_failed.append("below_minimum_aum")

    if not advisor.accepting_new_clients:
        reasons_failed.append("not_accepting_new_clients")

    return (len(reasons_failed) == 0, reasons_failed)


def eligibility_passes(client: Client, advisor: Advisor) -> bool:
    passed, _ = eligibility_check(client, advisor)
    return passed
