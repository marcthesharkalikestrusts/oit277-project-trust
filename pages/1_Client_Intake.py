"""Client intake form — simplified, human-readable, two-minute flow."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st
from dotenv import load_dotenv

from trustmatch.data_io import load_sample_clients
from trustmatch.labels import (
    ASSET_LABELS,
    COMM_LABELS,
    PURPOSE_LABELS,
    RISK_LABELS,
    TRUST_TYPE_LABELS,
)
from trustmatch.schemas import Client, Purpose, TrustType
from trustmatch.ui_theme import inject_theme

load_dotenv()
st.set_page_config(page_title="Client Intake — TrustMatch", layout="wide")
inject_theme()


US_STATES = [
    "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA", "HI", "ID",
    "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD", "MA", "MI", "MN", "MS",
    "MO", "MT", "NE", "NV", "NH", "NJ", "NM", "NY", "NC", "ND", "OH", "OK",
    "OR", "PA", "RI", "SC", "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV",
    "WI", "WY",
]

# Discrete net-worth options. 1M, then 2.5M increments to 100M, then a "100M+"
# bucket that maps to a representative UHNW figure for matching purposes.
_NW_NUMERIC: list[float] = [1.0] + [2.5 * i for i in range(1, 41)]  # 1, 2.5, 5, ... 100
NW_OPTIONS: list = _NW_NUMERIC + ["$100M+"]
NW_PLUS_BUCKET_USD = 150_000_000  # what "100M+" maps to internally


def _format_nw(v) -> str:
    if isinstance(v, str):
        return v
    if v < 10:
        return f"${v:.1f}M".replace(".0M", "M")
    return f"${v:.0f}M"


def _nw_default_from_assets(assets_usd: int):
    target_m = assets_usd / 1_000_000
    if target_m >= 100:
        return "$100M+"
    return min(_NW_NUMERIC, key=lambda x: abs(x - target_m))


def _nw_to_usd(selection) -> int:
    if isinstance(selection, str):
        return NW_PLUS_BUCKET_USD
    return int(selection * 1_000_000)


# ---------- header ----------

st.markdown(
    """
    <div class="tm-hero">
      <h1 class="tm-display">Tell us about your situation</h1>
      <p class="tm-subtitle">
        About two minutes. Nothing here is binding &mdash; your responses
        are used only to find advisors whose practice actually fits.
      </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ---------- sample client loader ----------

samples = load_sample_clients()
sample_lookup = {s.label: s for s in samples}
sample_options = ["— start fresh —"] + list(sample_lookup.keys())

with st.container():
    cols = st.columns([3, 2])
    with cols[0]:
        st.markdown("**Try a sample profile**")
        st.caption(
            "Loads a realistic profile so you can see end-to-end results "
            "without filling out the form. You can edit any field afterward."
        )
    with cols[1]:
        chosen_label = st.selectbox(
            "Sample profile",
            sample_options,
            label_visibility="collapsed",
            key="sample_picker",
        )
chosen = sample_lookup.get(chosen_label) if chosen_label != "— start fresh —" else None


def _d(field: str, fallback):
    return getattr(chosen, field) if chosen is not None else fallback


def _idx(values: list, target) -> int:
    try:
        return values.index(target)
    except ValueError:
        return 0


st.divider()


# ---------- form ----------

with st.form("client_intake", clear_on_submit=False):

    # SECTION A — about you
    st.markdown("### About you")

    a1, a2 = st.columns(2)
    name = a1.text_input(
        "Your name",
        value=_d("name", ""),
        placeholder="Jane Doe",
    )
    profession = a2.text_input(
        "Profession or industry",
        value=_d("profession", ""),
        placeholder="e.g. Software founder, physician, retired",
    )

    a3, a4 = st.columns(2)
    state_residence = a3.selectbox(
        "State of residence",
        US_STATES,
        index=_idx(US_STATES, _d("state_of_residence", "CA")),
    )
    desired_jx = a4.selectbox(
        "State you want your trust sitused in",
        US_STATES,
        index=_idx(
            US_STATES,
            _d("desired_trust_jurisdiction", _d("state_of_residence", "CA")),
        ),
        help=(
            "Often the same as your state of residence. Many clients site "
            "their trust elsewhere (South Dakota, Wyoming, Delaware, Nevada) "
            "for legal or tax reasons — DAPTs and dynasty trusts in particular."
        ),
    )

    assets_default = int(_d("estimated_assets_usd", 5_000_000))
    nw_value = st.select_slider(
        "Estimated net worth (USD)",
        options=NW_OPTIONS,
        value=_nw_default_from_assets(assets_default),
        format_func=_format_nw,
        help="Pick the closest bucket. Use “$100M+” for ultra-high-net-worth.",
    )
    assets_usd = _nw_to_usd(nw_value)
    st.caption(f"Using **{_format_nw(nw_value)}** — internally treated as ${assets_usd:,}")

    trust_keys = [t.value for t in TrustType]
    trust_type = st.selectbox(
        "Type of trust you're exploring",
        trust_keys,
        index=_idx(trust_keys, _d("desired_trust_type", TrustType.REVOCABLE).value),
        format_func=lambda k: TRUST_TYPE_LABELS.get(k, k),
        help=(
            "If you're not sure, pick the closest match. An advisor will "
            "discuss alternatives with you."
        ),
    )

    asset_keys = list(ASSET_LABELS.keys())
    asset_default = [a for a in _d("asset_types", []) if a in asset_keys]
    asset_types = st.multiselect(
        "What kinds of assets do you currently hold? (select all that apply)",
        asset_keys,
        default=asset_default,
        format_func=lambda k: ASSET_LABELS[k],
    )

    st.divider()

    # SECTION B — top priorities
    st.markdown("### Your top priorities")
    st.caption(
        "Pick up to three. Order matters &mdash; put your most important "
        "priority first. We'll weight your top pick the most."
    )

    purpose_keys = [p.value for p in Purpose]
    if chosen is not None:
        priorities_default = [chosen.primary_purpose.value] + [
            p.value for p in chosen.secondary_purposes
        ]
    else:
        priorities_default = []
    priority_keys = st.multiselect(
        "What you're trying to accomplish",
        purpose_keys,
        default=priorities_default[:3],
        max_selections=3,
        format_func=lambda k: PURPOSE_LABELS[k],
        label_visibility="collapsed",
    )

    st.divider()

    # SECTION C — how you work
    st.markdown("### How you work with advisors")
    st.caption(
        "These two questions help us match your temperament to advisors who "
        "work the way you prefer."
    )

    risk_keys = list(RISK_LABELS.keys())
    risk = st.radio(
        "Your risk orientation",
        risk_keys,
        index=_idx(risk_keys, _d("risk_tolerance", "moderate")),
        format_func=lambda k: RISK_LABELS[k],
    )

    comm_keys = list(COMM_LABELS.keys())
    comm = st.radio(
        "How you'd like your advisor to communicate",
        comm_keys,
        index=_idx(comm_keys, _d("communication_preference", "educational")),
        format_func=lambda k: COMM_LABELS[k],
    )

    st.divider()

    # SECTION D — anything else
    st.markdown("### Anything else we should know")
    st.caption(
        "Optional, but it's the most powerful field. We use what you write "
        "here to match your voice and values to each advisor's stated "
        "philosophy. A few sentences is plenty."
    )

    default_freeform = ""
    if chosen is not None:
        default_freeform = (chosen.situation + "\n\n" + chosen.priorities).strip()
    freeform = st.text_area(
        "Tell us about your situation, what's driving this conversation, "
        "and what you're looking for in an advisor.",
        value=default_freeform,
        height=180,
        placeholder=(
            "What's prompting this? What does success look like to you? "
            "Are there constraints or deadlines? What kind of advisor "
            "have you worked with in the past — what worked, what didn't?"
        ),
        label_visibility="collapsed",
    )

    st.markdown("")
    submitted = st.form_submit_button("Find my matches")


# ---------- submit handler ----------

if submitted:
    if not priority_keys:
        st.warning("Please pick at least one priority before continuing.")
    elif not freeform.strip():
        st.warning(
            "Please write a few sentences in the last section. The narrative-fit "
            "layer needs something to compare against the advisors' philosophies."
        )
    else:
        primary = Purpose(priority_keys[0])
        secondary = [Purpose(p) for p in priority_keys[1:]]

        client = Client(
            client_id=f"client_session_{abs(hash(freeform)) % 10**8}",
            state_of_residence=state_residence,
            desired_trust_jurisdiction=desired_jx,
            desired_trust_type=TrustType(trust_type),
            estimated_assets_usd=assets_usd,
            primary_purpose=primary,
            secondary_purposes=secondary,
            asset_types=asset_types,
            risk_tolerance=risk,
            communication_preference=comm,
            situation=freeform.strip(),
            priorities="",
            name=name.strip(),
            profession=profession.strip(),
            label=chosen.label if chosen else (name.strip() or "Custom client"),
        )
        st.session_state["client"] = client
        st.session_state.pop("matches_cache", None)
        st.session_state.pop("matches_client", None)

        st.success("Profile saved. Open **Match Results** in the sidebar to view advisors.")
        st.page_link("pages/2_Match_Results.py", label="Go to Match Results →")
