# Prospect Research & Outreach Agent

A Python tool for B2B sales research. Give it a company name (and website if you have it). It searches the web, reads the company's public pages and recent news, and returns a scored **prospect brief** and a **cold-email draft**. It works in batch from a CSV or a Google Sheet.

- **Lite mode (default): no AI model and no API key.** DuckDuckGo search + polite web scraping + keyword rules. Every field comes from text that was actually found; nothing is generated.
- **AI mode (optional):** the same pipeline on top of [GPT Researcher](https://github.com/assafelovic/gpt-researcher) (Apache-2.0) with a free Gemini key, for richer summaries.

The code is 100% Python.

## What a brief contains
industry, company summary, CPG relevance (keywords found), size hints, decision-makers found in search snippets, recent news, inferred pain points, contacts found on the site, an outreach hook, a drafted email, a **lead score (0-10)** and a **Hot / Warm / Cold** tier.

## How the lead score works (lite mode)
Four sub-scores (0-10) are computed from evidence, then combined in `prospect_agent/scoring.py`:

`score = 0.35*cpg_fit + 0.25*scale + 0.20*digital_gap + 0.20*buying_signal`

| Sub-score | Evidence it counts |
|---|---|
| cpg_fit | FMCG/CPG terms, retail and brand terms, product-category words |
| scale | pan-India reach, plants, distributor / outlet counts, years in business |
| digital_gap | distribution network found but no online ordering / B2B portal / app mentioned |
| buying_signal | recent headlines about expansion, launches, funding, plants, partnerships |

Hot >= 7, Warm >= 4, Cold < 4. No evidence means 0, never a guess. Change `WEIGHTS` and the keyword lists to match your own target customer.

## Setup
```bash
git clone https://github.com/yashi-7777/prospect-research-agent && cd prospect-research-agent
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run
```bash
# one company (website optional; it is looked up if missing)
python -m prospect_agent.cli --company "Dabur India" --website dabur.com

# many companies (CSV with columns: company, website)
python -m prospect_agent.cli --input companies_sample.csv --output briefs.csv

# Google Sheet shared as "anyone with the link": use its CSV export URL
python -m prospect_agent.cli --input "https://docs.google.com/spreadsheets/d/<ID>/export?format=csv"

# AI mode (optional): pip install -r requirements-ai.txt, put GOOGLE_API_KEY in .env
python -m prospect_agent.cli --company "Dabur India" --mode ai
```
The output CSV is sorted best lead first and opens directly in Google Sheets or Excel. Columns: company, website, lead_score, tier, industry, company_summary, cpg_relevance, company_size, decision_makers, recent_news, pain_points, contacts, outreach_hook, email_subject, email_body, sources, notes, error.

## Sample run (25 Dec 2026, lite mode, 3 companies)
| Company | Lead score | Tier | Note |
|---|---|---|---|
| Dabur India | 7.7 | Hot | website read |
| Parle Products | 7.4 | Hot | site blocks bots via robots.txt, so the score uses search snippets and news only |
| Haldiram's | 4.9 | Warm | |

## Limits (please read)
- Rules, not AI: it can mislabel a company (for example, Dabur's industry comes out as "Foods & Beverages" although it is mostly personal care) and it finds few decision-makers. Treat results as a starting point and verify names, news and contacts before emailing anyone.
- It **respects robots.txt**: pages a site forbids are skipped, and the `notes` column says so.
- Pages that need JavaScript to show their text are read as empty.
- DuckDuckGo sometimes throttles searches. The tool retries once, and the `--delay` flag (default 5 s) spaces out companies. For big lists use small batches.
- Drafts are never sent automatically. Follow each website's terms and the email rules that apply to you.

## Tests
```bash
pytest -q
```
16 tests: HTML parsing, website picking, link selection, people extraction, scoring, a full run with fake search/fetch, failure handling, CSV in/out, and the AI-mode wrapper (mocked).

## License
Apache-2.0.
