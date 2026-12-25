"""Usage:
  python -m prospect_agent.cli --company "Parle Products" --website parle.com
  python -m prospect_agent.cli --input companies.csv --output briefs.csv --delay 20
  python -m prospect_agent.cli --input "<google sheet csv export url>"
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
import time

from .agent import research_prospect
from .io_utils import read_companies, write_csv


async def run(rows: list[dict], delay: float, mode: str = "lite") -> list[dict]:
    results = []
    for i, row in enumerate(rows, 1):
        print(f"[{i}/{len(rows)}] {row['company']} ...", flush=True)
        res = await research_prospect(row["company"], row.get("website", ""), mode=mode)
        status = res["error"] or f"score {res['lead_score']} ({res['tier']})"
        print(f"    -> {status}", flush=True)
        results.append(res)
        if i < len(rows):
            await asyncio.sleep(delay)  # stay inside free-tier rate limits
    return results


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="AI prospect research & outreach agent")
    p.add_argument("--company", help="single company name")
    p.add_argument("--website", default="", help="website for --company")
    p.add_argument("--input", help="CSV path or Google Sheet CSV-export URL (columns: company, website)")
    p.add_argument("--output", default="prospect_briefs.csv")
    p.add_argument("--mode", choices=["lite", "ai"], default="lite", help="lite = no key (rules); ai = GPT Researcher + LLM key")
    p.add_argument("--delay", type=float, default=5.0, help="seconds between companies")
    args = p.parse_args(argv)

    if args.company:
        rows = [{"company": args.company, "website": args.website}]
    elif args.input:
        rows = read_companies(args.input)
    else:
        p.error("give --company or --input")
    if not rows:
        print("no companies found in input", file=sys.stderr)
        return 1

    start = time.time()
    results = asyncio.run(run(rows, args.delay, args.mode))
    write_csv(results, args.output)
    print(f"saved {len(results)} briefs to {args.output} in {time.time() - start:.0f}s")
    if len(rows) == 1:
        print(json.dumps(results[0], indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
