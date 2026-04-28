from trustmatch.eligibility import eligibility_check, eligibility_passes
from trustmatch.schemas import TrustType
from tests._factories import make_advisor, make_client


def test_ca_only_attorney_fails_for_sd_trust():
    advisor = make_advisor(bar_jurisdictions=["CA"], licensed_states=["CA"])
    client = make_client(desired_trust_jurisdiction="SD")
    passed, reasons = eligibility_check(client, advisor)
    assert not passed
    assert "attorney_not_admitted_in_jurisdiction" in reasons


def test_below_minimum_aum_fails():
    advisor = make_advisor(minimum_aum_usd=5_000_000)
    client = make_client(estimated_assets_usd=500_000)
    passed, reasons = eligibility_check(client, advisor)
    assert not passed
    assert "below_minimum_aum" in reasons


def test_trust_type_not_handled_fails():
    advisor = make_advisor(trust_types_handled=[TrustType.DAPT])
    client = make_client(desired_trust_type=TrustType.CRT)
    passed, reasons = eligibility_check(client, advisor)
    assert not passed
    assert "trust_type_not_handled" in reasons


def test_not_accepting_new_clients_fails():
    advisor = make_advisor(accepting_new_clients=False)
    passed, reasons = eligibility_check(make_client(), advisor)
    assert not passed
    assert "not_accepting_new_clients" in reasons


def test_non_attorney_uses_licensed_states_not_bar():
    advisor = make_advisor(
        role="wealth_manager",
        bar_jurisdictions=[],
        licensed_states=["CA"],
        trust_types_handled=[TrustType.REVOCABLE],
    )
    client = make_client(
        desired_trust_jurisdiction="CA", desired_trust_type=TrustType.REVOCABLE
    )
    assert eligibility_passes(client, advisor)


def test_happy_path():
    assert eligibility_passes(make_client(), make_advisor())
