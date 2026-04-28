"""Match results — ranked advisors with explanations."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st
from dotenv import load_dotenv

from trustmatch.data_io import load_advisors
from trustmatch.engine import match, match_no_explain
from trustmatch.hybrid import WEIGHTS_OVERALL
from trustmatch.labels import (
    PURPOSE_LABELS,
    ROLE_LABELS,
    TRUST_TYPE_LABELS,
)
from trustmatch.schemas import MatchResult
from trustmatch.structured import WEIGHTS_STRUCTURED
from trustmatch.ui_theme import fit_bar_html, fit_pct_html, inject_theme

load_dotenv()
st.set_page_config(page_title="Match Results — TrustMatch", layout="wide")
inject_theme()


client = st.session_state.get("client")
if client is None:
    st.markdown("### No profile yet")
    st.write(
        "Open **Client Intake** in the sidebar and either fill out the form "
        "or load a sample profile. Your matches will appear here."
    )
    st.page_link("pages/1_Client_Intake.py", label="Go to Client Intake →")
    st.stop()


advisors = load_advisors()
advisor_by_id = {a.advisor_id: a for a in advisors}


# ---------- summary strip ----------

display_name = client.name or client.label or "your profile"
st.markdown(
    f"<h1 class='tm-display'>Matches for {display_name}</h1>",
    unsafe_allow_html=True,
)

assets_str = f"${client.estimated_assets_usd:,}"
trust_str = TRUST_TYPE_LABELS.get(
    client.desired_trust_type.value, client.desired_trust_type.value
)
purpose_str = PURPOSE_LABELS.get(
    client.primary_purpose.value, client.primary_purpose.value
)
prof = f"{client.profession} &middot; " if client.profession else ""
st.markdown(
    f"<div class='tm-summary-strip'>{prof}<b>{assets_str}</b> "
    f"&middot; {trust_str.split(' — ')[0]} "
    f"&middot; trust sitused in {client.desired_trust_jurisdiction} "
    f"&middot; primary goal: {purpose_str}</div>",
    unsafe_allow_html=True,
)


# ---------- weight controls ----------

with st.expander("How is this ranking decided? (and how to adjust it)", expanded=False):
    st.markdown(
        """
        <div class="tm-explainer">
          <b>By default we weight your needs 65% and your personality 35%.</b><br><br>
          <b>Needs (65%)</b> &mdash; the structured fit between what you said
          you want (your priorities, asset mix, risk orientation, communication
          preference, wealth tier) and what each advisor handles in practice.<br><br>
          <b>Personality (35%)</b> &mdash; how closely the way you described
          your situation in your own words matches the way each advisor describes
          their philosophy. This catches things the categorical fields can't:
          temperament, complexity tolerance, family dynamics.<br><br>
          You can tilt the balance below. Increase the personality weight if
          you trust your written description more than your form answers;
          decrease it if you'd rather rank purely by hard fit.
        </div>
        """,
        unsafe_allow_html=True,
    )

    narrative_weight = st.slider(
        "Personality fit weight",
        min_value=0.0,
        max_value=1.0,
        value=float(WEIGHTS_OVERALL["narrative"]),
        step=0.05,
        help=(
            "0% = rank purely on hard requirements and structured fit. "
            "100% = rank purely on the prose match. Default 35%."
        ),
    )
    structured_weight = 1.0 - narrative_weight
    st.caption(
        f"Needs fit weight: **{structured_weight:.0%}** &middot; "
        f"Personality fit weight: **{narrative_weight:.0%}**"
    )

    with st.expander("Advanced: tune individual needs-fit components"):
        st.caption(
            "These are the five categorical signals that make up the needs-fit "
            "score. Defaults are set so primary purpose dominates and the rest "
            "fine-tune. Sliders auto-normalize to sum to 100%."
        )
        sw_purpose = st.slider(
            "Match on your primary purpose",
            0.0, 1.0, WEIGHTS_STRUCTURED["primary_purpose"], 0.05,
            help="How heavily we weight whether the advisor specializes in your top priority.",
        )
        sw_risk = st.slider(
            "Match on risk orientation",
            0.0, 1.0, WEIGHTS_STRUCTURED["risk_alignment"], 0.05,
            help="Conservative clients with aggressive advisors (or vice versa) score lower here.",
        )
        sw_comm = st.slider(
            "Match on communication style",
            0.0, 1.0, WEIGHTS_STRUCTURED["communication"], 0.05,
            help="High-touch vs executive-summary, etc.",
        )
        sw_asset = st.slider(
            "Match on asset specialization",
            0.0, 1.0, WEIGHTS_STRUCTURED["asset_match"], 0.05,
            help="Whether the advisor's specializations overlap with what you actually hold.",
        )
        sw_size = st.slider(
            "Match on typical client wealth tier",
            0.0, 1.0, WEIGHTS_STRUCTURED["client_size"], 0.05,
            help="HNW clients with UHNW-only advisors score lower here.",
        )

    raw = {
        "primary_purpose": sw_purpose,
        "risk_alignment": sw_risk,
        "communication": sw_comm,
        "asset_match": sw_asset,
        "client_size": sw_size,
    }
    total = sum(raw.values()) or 1.0
    structured_weights = {k: v / total for k, v in raw.items()}
    overall_weights = {"structured": structured_weight, "narrative": narrative_weight}

weights_changed = (
    structured_weights != WEIGHTS_STRUCTURED
    or overall_weights != WEIGHTS_OVERALL
)


# ---------- scoring ----------

def _matches() -> list[MatchResult]:
    cache_key = client.client_id
    if (
        "matches_cache" not in st.session_state
        or st.session_state.get("matches_client") != cache_key
    ):
        with st.spinner("Computing matches and generating explanations..."):
            results = match(client, advisors, top_k=5)
        st.session_state["matches_cache"] = results
        st.session_state["matches_client"] = cache_key
    return st.session_state["matches_cache"]


base_results = _matches()

if weights_changed:
    n_lookup = {r.advisor_id: r.narrative_score for r in base_results}

    def _cached_narrative(c, a):
        return n_lookup.get(a.advisor_id, 0.5)

    rescored = match_no_explain(
        client, advisors,
        top_k=5,
        structured_weights=structured_weights,
        overall_weights=overall_weights,
        narrative_scorer=_cached_narrative,
    )
    expl_lookup = {r.advisor_id: (r.explanation, r.friction) for r in base_results}
    for r in rescored:
        e, f = expl_lookup.get(r.advisor_id, (None, None))
        r.explanation = e
        r.friction = f
    results = rescored
else:
    results = base_results


# ---------- render cards ----------

if not results:
    st.warning(
        "No advisors passed the eligibility gates for this profile. "
        "Try a different jurisdiction or trust type."
    )
    st.stop()


for rank, r in enumerate(results, start=1):
    advisor = advisor_by_id[r.advisor_id]

    with st.container():
        st.markdown('<div class="tm-card">', unsafe_allow_html=True)

        header_cols = st.columns([6, 2])
        with header_cols[0]:
            st.markdown(
                f"<span class='tm-card-rank'>{rank:02d}</span>"
                f"<span class='tm-card-name'>{advisor.name}</span>"
                f"<div class='tm-card-firm'>{advisor.firm}</div>"
                f"<div class='tm-card-role'>"
                f"{ROLE_LABELS.get(advisor.role, advisor.role)} "
                f"&middot; {advisor.years_experience} yrs experience"
                f"</div>",
                unsafe_allow_html=True,
            )
        with header_cols[1]:
            st.markdown(
                f"<div style='text-align:right'>{fit_pct_html(r.overall_score)}"
                f"<div class='tm-card-role'>overall fit</div></div>"
                + fit_bar_html(r.overall_score),
                unsafe_allow_html=True,
            )

        st.markdown("---")

        body = st.columns([1, 1])

        with body[0]:
            st.markdown("**Eligibility**")
            checks = [
                f"Handles {TRUST_TYPE_LABELS.get(client.desired_trust_type.value, '').split(' — ')[0]}",
                f"Active in {client.desired_trust_jurisdiction}",
                f"Takes clients at your wealth level (${client.estimated_assets_usd:,})",
                "Currently accepting new clients",
            ]
            st.markdown(
                "<ul class='tm-checklist'>"
                + "".join(f"<li>{c}</li>" for c in checks)
                + "</ul>",
                unsafe_allow_html=True,
            )

            st.markdown("**Needs fit**")
            st.markdown(
                f"<span class='tm-subscore-label'>composite</span> "
                f"<span class='tm-subscore'><b>{r.structured_score:.0%}</b></span>",
                unsafe_allow_html=True,
            )
            component_labels = {
                "primary_purpose":  "Your primary purpose",
                "risk_alignment":   "Risk orientation",
                "communication":    "Communication style",
                "asset_match":      "Asset specialization",
                "client_size":      "Wealth tier",
            }
            for k, v in r.structured_breakdown.items():
                st.markdown(
                    f"<span class='tm-subscore-label'>{component_labels.get(k, k)}</span>"
                    f"<span class='tm-subscore' style='float:right'>{v:.0%}</span>"
                    + fit_bar_html(v),
                    unsafe_allow_html=True,
                )

            st.markdown("**Personality fit**")
            st.markdown(
                f"<span class='tm-subscore'>{r.narrative_score:.0%}</span>"
                + fit_bar_html(r.narrative_score),
                unsafe_allow_html=True,
            )

        with body[1]:
            st.markdown("**Why this advisor**")
            if r.explanation:
                st.write(r.explanation)
            else:
                st.caption(
                    "Match generated based on structured fit signals. "
                    "(Set ANTHROPIC_API_KEY to enable narrative explanations.)"
                )
            if r.friction:
                st.markdown(
                    "<div class='tm-friction-box'>"
                    "<div class='tm-friction-label'>Things to consider</div>"
                    f"{r.friction}"
                    "</div>",
                    unsafe_allow_html=True,
                )

            with st.expander("Read this advisor's full philosophy"):
                if advisor.personal_bio:
                    st.markdown("**A bit about myself**")
                    st.write(advisor.personal_bio)
                st.markdown("**Philosophy**")
                st.write(advisor.philosophy)
                st.markdown("**A representative engagement**")
                st.write(advisor.representative_engagement)

        st.markdown("</div>", unsafe_allow_html=True)
