"""Visual theme — restrained, editorial, private-wealth-advisory.

Off-white background, deep oxblood accent, serif display, sans-serif body.
Colors and base contrast are set in `.streamlit/config.toml`; this module
adds typography and component styles (cards, badges, fit bars).
"""

from __future__ import annotations

import streamlit as st

ACCENT = "#7B1F1F"          # deep oxblood
ACCENT_SOFT = "#E8D6D6"
INK = "#1F1B16"
PAPER = "#FAFAF7"
RULE = "#D9D5CD"
MUTED = "#6E665C"


_CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@500;600;700&family=Inter:wght@300;400;500;600&display=swap');

html, body, [class*="css"], [data-testid="stAppViewContainer"] {{
  font-family: 'Inter', system-ui, sans-serif;
}}

h1, h2, h3, h4 {{
  font-family: 'Playfair Display', Georgia, serif !important;
  color: {INK};
  letter-spacing: -0.01em;
}}
h1 {{ font-weight: 600; }}

.tm-display {{
  font-family: 'Playfair Display', Georgia, serif;
  font-size: 3.0rem;
  margin: 0.15em 0 0.05em 0;
  font-weight: 600;
  color: {INK};
  line-height: 1.1;
}}
.tm-subtitle {{
  font-family: 'Inter', sans-serif;
  font-size: 1.05rem;
  color: {MUTED};
  max-width: 60ch;
  line-height: 1.55;
}}
.tm-hero {{
  border-bottom: 1px solid {RULE};
  padding-bottom: 1.4rem;
  margin-bottom: 1.4rem;
}}

.tm-step-card {{
  background: #FFFFFF;
  border: 1px solid {RULE};
  border-radius: 6px;
  padding: 1.1rem 1.3rem;
  height: 100%;
}}
.tm-step-num {{
  font-family: 'Playfair Display', Georgia, serif;
  color: {ACCENT};
  font-size: 1.4rem;
  font-weight: 600;
}}
.tm-step-title {{
  font-family: 'Playfair Display', Georgia, serif;
  font-size: 1.15rem;
  font-weight: 600;
  color: {INK};
  margin: 0.2rem 0 0.4rem 0;
}}
.tm-step-body {{
  color: {INK};
  font-size: 0.95rem;
  line-height: 1.5;
}}

.tm-card {{
  background: #FFFFFF;
  border: 1px solid {RULE};
  border-radius: 6px;
  padding: 1.4rem 1.6rem;
  margin-bottom: 1.0rem;
}}
.tm-card-rank {{
  font-family: 'Playfair Display', Georgia, serif;
  color: {ACCENT};
  font-size: 1.6rem;
  font-weight: 600;
  margin-right: 0.6rem;
}}
.tm-card-name {{
  font-family: 'Playfair Display', Georgia, serif;
  font-size: 1.45rem;
  font-weight: 600;
  color: {INK};
  display: inline;
}}
.tm-card-firm {{
  color: {MUTED};
  font-size: 0.95rem;
  margin-top: 0.1rem;
}}
.tm-card-role {{
  color: {MUTED};
  font-size: 0.85rem;
  text-transform: uppercase;
  letter-spacing: 0.08em;
}}
.tm-fit-bar {{
  background-color: {ACCENT_SOFT};
  border-radius: 3px;
  height: 8px;
  width: 100%;
  margin: 0.4rem 0 0.2rem 0;
  overflow: hidden;
}}
.tm-fit-bar-fill {{
  background-color: {ACCENT};
  height: 100%;
}}
.tm-fit-pct {{
  font-family: 'Playfair Display', Georgia, serif;
  font-size: 1.6rem;
  font-weight: 600;
  color: {ACCENT};
}}
.tm-friction-box {{
  border-left: 3px solid {ACCENT};
  background: #F7F2F2;
  padding: 0.7rem 0.9rem;
  margin-top: 0.6rem;
  font-size: 0.93rem;
  color: {INK};
}}
.tm-friction-label {{
  text-transform: uppercase;
  letter-spacing: 0.1em;
  font-size: 0.72rem;
  color: {ACCENT};
  font-weight: 600;
  margin-bottom: 0.25rem;
}}
.tm-checklist {{ padding-left: 0; margin: 0; }}
.tm-checklist li {{
  list-style: none;
  padding-left: 0;
  margin-bottom: 0.2rem;
  font-size: 0.93rem;
  color: {INK};
}}
.tm-checklist li::before {{
  content: "\\2713  ";
  color: #2F7A3E;
  font-weight: 600;
}}
.tm-subscore {{ font-size: 0.92rem; color: {INK}; }}
.tm-subscore-label {{ color: {MUTED}; font-size: 0.85rem; }}

.tm-summary-strip {{
  background: #FFFFFF;
  border: 1px solid {RULE};
  border-left: 4px solid {ACCENT};
  padding: 0.8rem 1.1rem;
  margin-bottom: 1.2rem;
  font-size: 1.0rem;
  color: {INK};
}}

.tm-explainer {{
  background: #FFFFFF;
  border: 1px solid {RULE};
  border-left: 3px solid {ACCENT};
  padding: 0.9rem 1.1rem;
  margin: 0.5rem 0 1.2rem 0;
  color: {INK};
  font-size: 0.95rem;
  line-height: 1.55;
}}

[data-testid="stMetricValue"] {{
  font-family: 'Playfair Display', Georgia, serif;
}}

.stButton > button {{
  background-color: {ACCENT};
  color: white;
  border: 1px solid {ACCENT};
  border-radius: 3px;
  padding: 0.5rem 1.4rem;
  font-weight: 500;
}}
.stButton > button:hover {{
  background-color: #5A1717;
  border-color: #5A1717;
  color: white;
}}
</style>
"""


def inject_theme() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)


def fit_bar_html(score: float) -> str:
    pct = max(0.0, min(1.0, score)) * 100
    return (
        f'<div class="tm-fit-bar"><div class="tm-fit-bar-fill" '
        f'style="width:{pct:.1f}%"></div></div>'
    )


def fit_pct_html(score: float) -> str:
    return f'<span class="tm-fit-pct">{score * 100:.0f}%</span>'
