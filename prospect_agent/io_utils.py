"""CSV / Google Sheet (CSV export link) in, CSV out."""
from __future__ import annotations

import csv
import io
import urllib.request

OUT_COLUMNS = [
    "company", "website", "lead_score", "tier", "industry", "company_summary",
    "cpg_relevance", "company_size", "decision_makers", "recent_news",
    "pain_points", "contacts", "outreach_hook", "email_subject", "email_body", "sources", "notes", "error",
]


def _text(source: str) -> str:
    if source.startswith(("http://", "https://")):
        # Works for a Google Sheet shared as "anyone with the link":
        # https://docs.google.com/spreadsheets/d/<ID>/export?format=csv
        with urllib.request.urlopen(source, timeout=30) as resp:
            return resp.read().decode("utf-8-sig")
    with open(source, encoding="utf-8-sig", newline="") as fh:
        return fh.read()


def read_companies(source: str) -> list[dict]:
    """Rows need a 'company' column; 'website' is optional."""
    reader = csv.DictReader(io.StringIO(_text(source)))
    rows = []
    for row in reader:
        row = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
        if row.get("company"):
            rows.append({"company": row["company"], "website": row.get("website", "")})
    return rows


def flatten(result: dict) -> dict:
    out = {c: result.get(c, "") for c in OUT_COLUMNS}
    for key in ("decision_makers", "recent_news", "pain_points", "contacts", "sources"):
        val = result.get(key) or []
        out[key] = " | ".join(val) if isinstance(val, list) else str(val)
    return out


def write_csv(results: list[dict], path: str) -> None:
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=OUT_COLUMNS)
        writer.writeheader()
        for r in sorted(results, key=lambda r: float(r.get("lead_score") or 0), reverse=True):
            writer.writerow(flatten(r))
