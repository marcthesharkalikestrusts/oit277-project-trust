"""Browse the full advisor roster — read every profile without filling out the form."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st
from dotenv import load_dotenv

from trustmatch.data_io import load_advisors
from trustmatch.labels import (
    ASSET_LABELS,
    COMM_LABELS,
    FEE_LABELS,
    PURPOSE_LABELS,
    RISK_LABELS,
    ROLE_LABELS,
    TRUST_TYPE_LABELS,
)
from trustmatch.ui_theme import inject_theme

load_dotenv()
st.set_page_config(page_title="Browse Advisors — TrustMatch", layout="wide")
inject_theme()


# ---------- header ----------

st.markdown(
    """
    <div class="tm-hero">
      <h1 class="tm-display">Advisor roster</h1>
      <p class="tm-subtitle">
        Every advisor in the marketplace, in alphabetical order. Filter by
        role, jurisdiction, or trust type to narrow the list.
      </p>
    </div>
    """,
    unsafe_allow_html=True,
)


advisors = load_advisors()


# ---------- filters ----------

f1, f2, f3 = st.columns(3)
all_roles = sorted({a.role for a in advisors})
all_jx = sorted({s for a in advisors for s in (a.bar_jurisdictions or a.licensed_states)})
all_trust_types = sorted({t.value for a in advisors for t in a.trust_types_handled})

role_filter = f1.multiselect(
    "Filter by role",
    all_roles,
    default=[],
    format_func=lambda r: ROLE_LABELS.get(r, r),
    placeholder="All roles",
)
jx_filter = f2.multiselect(
    "Filter by state",
    all_jx,
    default=[],
    placeholder="All states",
)
trust_filter = f3.multiselect(
    "Filter by trust type they handle",
    all_trust_types,
    default=[],
    format_func=lambda t: TRUST_TYPE_LABELS.get(t, t).split(" — ")[0],
    placeholder="All trust types",
)


def _matches_filters(a) -> bool:
    if role_filter and a.role not in role_filter:
        return False
    if jx_filter:
        states = set(a.bar_jurisdictions) | set(a.licensed_states)
        if not (set(jx_filter) & states):
            return False
    if trust_filter:
        if not (set(trust_filter) & {t.value for t in a.trust_types_handled}):
            return False
    return True


filtered = sorted(
    [a for a in advisors if _matches_filters(a)],
    key=lambda a: a.name,
)

st.caption(f"Showing {len(filtered)} of {len(advisors)} advisors.")
st.divider()


# ---------- cards ----------

if not filtered:
    st.info("No advisors match those filters. Try broadening your selection.")
    st.stop()


def _money(n: int) -> str:
    if n >= 1_000_000:
        return f"${n / 1_000_000:.1f}M".replace(".0M", "M")
    return f"${n:,}"


for a in filtered:
    with st.container():
        st.markdown('<div class="tm-card">', unsafe_allow_html=True)

        header_cols = st.columns([6, 2])
        with header_cols[0]:
            st.markdown(
                f"<span class='tm-card-name'>{a.name}</span>"
                f"<div class='tm-card-firm'>{a.firm}</div>"
                f"<div class='tm-card-role'>"
                f"{ROLE_LABELS.get(a.role, a.role)} "
                f"&middot; {a.years_experience} yrs"
                f"</div>",
                unsafe_allow_html=True,
            )
        with header_cols[1]:
            jurisdictions = a.bar_jurisdictions or a.licensed_states
            st.markdown(
                f"<div style='text-align:right; color:#6E665C; font-size:0.85rem'>"
                f"<b style='color:#1F1B16'>Active in:</b> {', '.join(jurisdictions)}"
                f"<br><b style='color:#1F1B16'>Min. AUM:</b> {_money(a.minimum_aum_usd)}"
                f"<br><b style='color:#1F1B16'>Fees:</b> {FEE_LABELS.get(a.fee_structure, a.fee_structure)}"
                f"</div>",
                unsafe_allow_html=True,
            )

        st.markdown("---")

        body = st.columns([1, 2])

        with body[0]:
            st.markdown("**Trust types handled**")
            for t in a.trust_types_handled:
                st.caption("• " + TRUST_TYPE_LABELS.get(t.value, t.value).split(" — ")[0])

            st.markdown("**Specializes in**")
            for p in a.primary_purposes:
                st.caption("• " + PURPOSE_LABELS.get(p.value, p.value))

            if a.asset_specializations:
                st.markdown("**Asset focus**")
                for asset in a.asset_specializations:
                    st.caption("• " + ASSET_LABELS.get(asset, asset))

        with body[1]:
            if a.personal_bio:
                st.markdown("**A bit about myself**")
                st.write(a.personal_bio)

            st.markdown("**Philosophy**")
            st.write(a.philosophy)

            st.markdown("**A representative engagement**")
            st.write(a.representative_engagement)

            meta = st.columns(2)
            meta[0].caption(
                f"**Risk orientation:** {RISK_LABELS.get(a.risk_orientation, a.risk_orientation).split(' — ')[0]}"
            )
            meta[1].caption(
                f"**Communication:** {COMM_LABELS.get(a.communication_style, a.communication_style).split(' — ')[0]}"
            )

        st.markdown("</div>", unsafe_allow_html=True)
