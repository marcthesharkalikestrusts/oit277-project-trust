"""TrustMatch — Streamlit entrypoint / homepage."""

from __future__ import annotations

import streamlit as st
from dotenv import load_dotenv

from trustmatch.ui_theme import inject_theme

load_dotenv()

st.set_page_config(
    page_title="TrustMatch",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()


# ---------- hero ----------

st.markdown(
    """
    <div class="tm-hero">
      <h1 class="tm-display">TrustMatch</h1>
      <p class="tm-subtitle">
        Find a trust advisor whose practice actually fits your situation.
        Not the firm with the biggest brand &mdash; the advisor whose expertise,
        philosophy, and working style line up with yours.
      </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ---------- how it works ----------

st.markdown("### How it works")

step_cols = st.columns(3)
steps = [
    ("01", "Tell us about you", (
        "A short intake form: where you live, what kind of trust you're "
        "exploring, your financial situation, and what you care about most. "
        "Takes about two minutes."
    )),
    ("02", "We match on two layers", (
        "<b>Needs fit</b> &mdash; can this advisor legally serve you, and "
        "does their expertise match what you're trying to do?<br><br>"
        "<b>Personality fit</b> &mdash; does the way they describe their "
        "practice match the way you describe your situation?"
    )),
    ("03", "Review and choose", (
        "You see the top three to five advisors as ranked cards: an overall "
        "fit score, a breakdown of how each layer scored, an explanation of "
        "why this advisor in particular, and an honest note on any potential "
        "mismatch."
    )),
]
for col, (num, title, body) in zip(step_cols, steps):
    with col:
        st.markdown(
            f"""
            <div class="tm-step-card">
              <div class="tm-step-num">{num}</div>
              <div class="tm-step-title">{title}</div>
              <div class="tm-step-body">{body}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("")
st.markdown("### How the matching works")

st.markdown(
    """
    <div class="tm-explainer">
      We don't just rank advisors by who has the best reviews. We run your
      intake through three filters in order:
      <br><br>
      <b>1. Eligibility (hard requirements).</b> Is this advisor licensed in
      your trust's jurisdiction? Do they handle the type of trust you want?
      Do they take clients at your asset level? If any answer is no, they're
      removed from the list &mdash; period. An advisor who can't legally serve
      you should never appear, regardless of how impressive their resume reads.
      <br><br>
      <b>2. Needs fit (structured).</b> We score each remaining advisor against
      your specific needs &mdash; primary purpose (estate planning, asset
      protection, charitable giving, etc.), the assets you actually hold,
      whether they typically work with clients at your wealth level, and
      whether their stated risk orientation matches yours.
      <br><br>
      <b>3. Personality fit (narrative).</b> We compare the way you describe
      your situation in your own words to the way each advisor describes their
      philosophy and practice. Two advisors with identical credentials can
      have very different temperaments &mdash; this layer surfaces that.
      <br><br>
      The final ranking blends needs fit (65%) and personality fit (35%) by
      default. You can tilt that balance on the results page.
    </div>
    """,
    unsafe_allow_html=True,
)


# ---------- nav ----------

st.markdown("### Get started")
nav = st.columns(2)
with nav[0]:
    st.page_link(
        "pages/1_Client_Intake.py",
        label="Start the intake form  →",
        help="Two minutes, then you'll see your matches.",
    )
with nav[1]:
    st.page_link(
        "pages/3_Browse_Advisors.py",
        label="Browse the advisor roster",
        help="Read each advisor's full philosophy without filling out the form.",
    )
