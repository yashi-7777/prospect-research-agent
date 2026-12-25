import asyncio
import csv
import json

import pytest

from prospect_agent import agent, io_utils, scoring

GOOD = json.dumps({
    "industry": "Packaged foods", "company_summary": "Makes biscuits.",
    "cpg_relevance": "Core FMCG.", "company_size": "unknown",
    "decision_makers": ["A B - Head of Sales"], "recent_news": ["Opened a plant"],
    "pain_points": ["Distributor visibility"], "outreach_hook": "Congrats on the plant.",
    "scores": {"cpg_fit": 10, "scale": 8, "digital_gap": 5, "buying_signal": 5},
    "email_subject": "Quick idea", "email_body": "Hi ...",
})


def test_extract_json_handles_fences_and_noise():
    reply = "Sure!\n```json\n" + GOOD + "\n```\nHope it helps"
    assert scoring.extract_json(reply)["industry"] == "Packaged foods"


def test_extract_json_rejects_garbage():
    with pytest.raises(ValueError):
        scoring.extract_json("no json here")


def test_lead_score_is_weighted_and_clamped():
    assert scoring.lead_score({"cpg_fit": 10, "scale": 10, "digital_gap": 10, "buying_signal": 10}) == 10.0
    assert scoring.lead_score({"cpg_fit": 99, "scale": -5}) == 3.5  # clamps to 10 and 0
    assert scoring.lead_score({}) == 0.0
    assert scoring.lead_score({"cpg_fit": 10, "scale": 8, "digital_gap": 5, "buying_signal": 5}) == 7.5


def test_tiers():
    assert [scoring.tier(x) for x in (8, 7, 5, 3.9)] == ["Hot", "Hot", "Warm", "Cold"]


def test_build_brief_fills_missing_fields():
    brief = scoring.build_brief('{"industry": "Dairy"}')
    assert brief["industry"] == "Dairy" and brief["company_size"] == "unknown"
    assert brief["decision_makers"] == [] and brief["lead_score"] == 0.0


def test_research_prospect_success(monkeypatch):
    async def fake(query, prompt):
        assert "Parle" in query and "Parle" in prompt
        return GOOD, ["https://a.com", "https://b.com"]

    monkeypatch.setattr(agent, "_run_researcher", fake)
    res = asyncio.run(agent.research_prospect("Parle", "parle.com", mode="ai"))
    assert res["lead_score"] == 7.5 and res["tier"] == "Hot" and not res["error"]
    assert res["sources"] == ["https://a.com", "https://b.com"]


def test_research_prospect_returns_error_not_exception(monkeypatch):
    async def boom(query, prompt):
        raise RuntimeError("rate limited")

    async def no_sleep(_):
        return None

    monkeypatch.setattr(agent, "_run_researcher", boom)
    monkeypatch.setattr(agent.asyncio, "sleep", no_sleep)
    res = asyncio.run(agent.research_prospect("X", retries=1, mode="ai"))
    assert "rate limited" in res["error"]


def test_csv_roundtrip_sorted_by_score(tmp_path):
    src = tmp_path / "in.csv"
    src.write_text("Company,Website\nAlpha,a.com\n,skip.com\nBeta,\n", encoding="utf-8")
    rows = io_utils.read_companies(str(src))
    assert rows == [{"company": "Alpha", "website": "a.com"}, {"company": "Beta", "website": ""}]
    out = tmp_path / "out.csv"
    results = [
        {"company": "Low", "lead_score": 2.0, "decision_makers": ["x", "y"], "sources": ["u"]},
        {"company": "High", "lead_score": 9.0},
    ]
    io_utils.write_csv(results, str(out))
    got = list(csv.DictReader(open(out, encoding="utf-8-sig")))
    assert [r["company"] for r in got] == ["High", "Low"]
    assert got[1]["decision_makers"] == "x | y"
