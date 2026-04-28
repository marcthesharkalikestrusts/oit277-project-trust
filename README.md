# TrustMatch

A fit-based marketplace prototype for trust advisory services. Built as a class
prototype for Stanford GSB OIT 277 and as an early prototype for the Veros
marketplace product.

TrustMatch ranks trust-services advisors against a client's situation across
three layers — **eligibility** (hard gates), **structured fit** (categorical
similarity), and **narrative fit** (embedding similarity on free text) — and
generates a plain-language explanation for every top match.

## Why three layers (not just embeddings)

Pure embedding similarity on advisor profiles produces a long-tail
recommendation distribution and, more importantly, is legally wrong for trust
services: an advisor who cannot practice in the relevant jurisdiction should
never appear in any client's list. Eligibility is a hard gate, structured fit
handles dimensions where exact matching matters (trust type, jurisdiction,
asset minimum), and embeddings handle the parts that are genuinely semantic
(philosophy, communication style, family dynamics).

## Run it

```bash
git clone <repo>
cd trustmatch
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # then add OPENAI_API_KEY and ANTHROPIC_API_KEY
python scripts/seed_embeddings.py   # one-time, ~30s
streamlit run app.py
```

The app is fully usable without API keys — narrative scores fall back to a
neutral 0.5 and explanations to a generic line — but you lose the most
interesting parts of the demo.

## Architecture

```mermaid
flowchart LR
  C[Client intake] --> E{Eligibility}
  E -- pass --> S[Structured score]
  E -- pass --> N[Narrative score]
  E -- fail --> X[Drop]
  S --> H[Hybrid combine 0.65/0.35]
  N --> H
  H --> R[Top 5]
  R --> L[Claude explanation]
  L --> UI[Match cards]
```

The matching engine lives in `trustmatch/`:

- `eligibility.py` — boolean gates: jurisdiction, trust type, AUM minimum, accepting clients
- `structured.py` — five weighted components (purpose, risk, comms, asset mix, client size)
- `narrative.py` — `text-embedding-3-small` cosine similarity on philosophy/situation
- `hybrid.py` — weighted combination
- `engine.py` — orchestrator, with a fast `match_no_explain()` used by the live weight slider
- `explain.py` — Claude Sonnet 4.5 generates a 2–3 sentence rationale + 1-line friction
- `analytics.py` — Gini, proposal counts, K-means clusters, filter funnel

## Design decisions

- **Structured-heavy hybrid (0.65 / 0.35).** Two clients with similar prose can
  have radically different jurisdictional needs that the structured layer
  captures cleanly. Narrative remains a meaningful 35% because it captures
  things categorical fields cannot.
- **Interpretability over black-box optimization.** Weights, adjacency maps,
  and tier boundaries are module-level constants with comments. A reviewer
  should be able to read the code and explain why match #2 was ranked above
  match #3.
- **Hand-curated synthetic data.** 25 advisors form 5 tight clusters of 4,
  3 multi-jurisdiction bridges, and 2 narrow specialists. This is the same
  cluster/bridge/outlier pattern from the OIT 277 lab, applied to trust
  advisory.
- **No ML training.** No fine-tuning, no learned weights. Everything is rules
  + embeddings + LLM calls.

## Tests

```bash
pytest tests/
```

The test suite covers eligibility filtering, structured-component scoring,
adjacency-map symmetry, and an end-to-end run on every sample client. The LLM
explanation module is intentionally untested in `tests/` — it is an integration
test that requires an API key.

## Out of scope

No accounts, no database, no booking flow, no payments, no advisor-side
intake, no mobile-responsive layout. JSON files only. Local demo only.
