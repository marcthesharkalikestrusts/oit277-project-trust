"""Claude-powered match explanations.

For each top-K match, generate a 2-3 sentence rationale and an honest
"things to consider" line. The prompt is constrained to the facts we
already have so the model cannot hallucinate credentials or jurisdictions.
On any failure (no API key, malformed JSON, network error) we return a
generic fallback — never let the LLM break the page.
"""

from __future__ import annotations

import json
import os
import re

from trustmatch.schemas import Advisor, Client, MatchResult

EXPLAIN_MODEL = "claude-sonnet-4-5"
EXPLAIN_MAX_TOKENS = 300
EXPLAIN_TEMPERATURE = 0.4


PROMPT_TEMPLATE = """You are explaining to a high-net-worth client why a particular trust-services advisor was \
recommended for them. Be specific, honest, and grounded only in the facts provided. Do not \
embellish credentials. If something is a stretch, name it.

CLIENT
- State of residence: {state}
- Desired trust jurisdiction: {jurisdiction}
- Trust type: {trust_type}
- Estimated assets: ${assets:,}
- Primary purpose: {primary_purpose}
- Risk tolerance: {risk}
- Communication preference: {comms}
- Situation (their words): {situation}

ADVISOR
- Name: {advisor_name}
- Role: {role}
- Firm: {firm}
- Specializations: {specializations}
- Communication style: {communication_style}
- Philosophy: {philosophy}

FIT SIGNALS
- Structured score: {structured_score:.0%} ({structured_breakdown})
- Narrative score: {narrative_score:.0%}

Return a JSON object with exactly two keys:
{{
  "explanation": "<2-3 sentences. Reference specific signals. Use the advisor's first name.>",
  "friction":    "<1 sentence. A real consideration or potential mismatch. Be honest, not promotional.>"
}}

Return ONLY the JSON. Do not invent credentials or details not present above."""


def _format_breakdown(b: dict[str, float]) -> str:
    return ", ".join(f"{k}={v:.2f}" for k, v in b.items())


def _build_prompt(client: Client, advisor: Advisor, result: MatchResult) -> str:
    return PROMPT_TEMPLATE.format(
        state=client.state_of_residence,
        jurisdiction=client.desired_trust_jurisdiction,
        trust_type=client.desired_trust_type.value,
        assets=client.estimated_assets_usd,
        primary_purpose=client.primary_purpose.value,
        risk=client.risk_tolerance,
        comms=client.communication_preference,
        situation=client.situation,
        advisor_name=advisor.name,
        role=advisor.role,
        firm=advisor.firm,
        specializations=", ".join(advisor.asset_specializations) or "general",
        communication_style=advisor.communication_style,
        philosophy=advisor.philosophy,
        structured_score=result.structured_score,
        structured_breakdown=_format_breakdown(result.structured_breakdown),
        narrative_score=result.narrative_score,
    )


def _anthropic_client():
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return None
    try:
        from anthropic import Anthropic
    except ImportError:
        return None
    return Anthropic(api_key=api_key)


_FENCE_RE = re.compile(r"```(?:json)?\s*([\s\S]*?)```", re.IGNORECASE)


def _extract_json(text: str) -> dict | None:
    candidates: list[str] = []
    m = _FENCE_RE.search(text)
    if m:
        candidates.append(m.group(1).strip())
    candidates.append(text.strip())
    # last resort: first {...} block
    brace = re.search(r"\{[\s\S]*\}", text)
    if brace:
        candidates.append(brace.group(0))
    for c in candidates:
        try:
            return json.loads(c)
        except json.JSONDecodeError:
            continue
    return None


_FALLBACK = ("Match generated based on structured fit signals.", None)


def explain_match(
    client: Client, advisor: Advisor, result: MatchResult
) -> tuple[str, str | None]:
    """Returns (explanation, friction). Falls back gracefully on any failure."""
    sdk_client = _anthropic_client()
    if sdk_client is None:
        return _FALLBACK

    try:
        prompt = _build_prompt(client, advisor, result)
        msg = sdk_client.messages.create(
            model=EXPLAIN_MODEL,
            max_tokens=EXPLAIN_MAX_TOKENS,
            temperature=EXPLAIN_TEMPERATURE,
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(
            block.text for block in msg.content if getattr(block, "type", None) == "text"
        )
        parsed = _extract_json(text)
        if not parsed:
            return _FALLBACK
        explanation = str(parsed.get("explanation") or "").strip()
        friction = parsed.get("friction")
        friction = str(friction).strip() if friction else None
        if not explanation:
            return _FALLBACK
        return (explanation, friction)
    except Exception:
        return _FALLBACK
