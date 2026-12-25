"""Parse the LLM brief and compute a transparent, deterministic lead score."""
from __future__ import annotations

import json
import re

WEIGHTS = {"cpg_fit": 0.35, "scale": 0.25, "digital_gap": 0.20, "buying_signal": 0.20}
LIST_KEYS = ("decision_makers", "recent_news", "pain_points")
TEXT_KEYS = (
    "industry", "company_summary", "cpg_relevance", "company_size",
    "outreach_hook", "email_subject", "email_body",
)


def extract_json(text: str) -> dict:
    """Pull the first JSON object out of an LLM reply (handles ``` fences)."""
    if not text:
        raise ValueError("empty model reply")
    cleaned = re.sub(r"```(?:json)?", "", text).strip()
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start == -1 or end <= start:
        raise ValueError("no JSON object found in model reply")
    return json.loads(cleaned[start : end + 1])


def _num(value) -> float:
    try:
        return max(0.0, min(10.0, float(value)))
    except (TypeError, ValueError):
        return 0.0


def lead_score(scores: dict) -> float:
    """Weighted 0-10 score, rounded to one decimal."""
    total = sum(_num((scores or {}).get(k)) * w for k, w in WEIGHTS.items())
    return round(total, 1)


def tier(score: float) -> str:
    return "Hot" if score >= 7 else "Warm" if score >= 4 else "Cold"


def build_brief(raw_reply: str) -> dict:
    data = extract_json(raw_reply)
    brief = {k: str(data.get(k) or "unknown").strip() for k in TEXT_KEYS}
    for key in LIST_KEYS:
        val = data.get(key) or []
        brief[key] = [str(v).strip() for v in val if str(v).strip()] if isinstance(val, list) else [str(val)]
    scores = data.get("scores") if isinstance(data.get("scores"), dict) else {}
    brief["scores"] = {k: _num(scores.get(k)) for k in WEIGHTS}
    brief["lead_score"] = lead_score(brief["scores"])
    brief["tier"] = tier(brief["lead_score"])
    return brief
