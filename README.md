# AI Prospect Research & Outreach Agent

A Python sales-research agent built **on top of [GPT Researcher](https://github.com/assafelovic/gpt-researcher)** (Apache-2.0). Give it a company name and website; it searches the web, reads the pages and recent news, and returns a scored **prospect brief** plus a **personalised cold-email draft**. It runs in batch from a CSV or a Google Sheet.

> Credit: the web search, scraping and research engine is GPT Researcher by Assaf Elovic and contributors, installed as a dependency. Everything in `prospect_agent/` is the sales layer on top. The code is 100% Python.

## What it does
| Piece | File |
|---|---|
| Prospect brief prompt (industry, CPG relevance, size, decision-makers, news, pain points, outreach hook) | `prospect_agent/prompts.py` |
| Transparent lead score (0-10) and Hot / Warm / Cold tier | `prospect_agent/scoring.py` |
| Research with retry and back-off for free-tier rate limits | `prospect_agent/agent.py` |
| CSV / Google Sheet (CSV export link) in, CSV out | `prospect_agent/io_utils.py` |
| Command line | `prospect_agent/cli.py` |
| Free defaults: Gemini (free key) + DuckDuckGo (no key) | `prospect_agent/config.py` |

## Lead score
Four sub-scores (0-10) come from the model, based only on the sources it found. The final score is computed in plain Python so you can see and change it:

`score = 0.35*cpg_fit + 0.25*scale + 0.20*digital_gap + 0.20*buying_signal`

Hot >= 7, Warm >= 4, Cold < 4. Edit `WEIGHTS` in `prospect_agent/scoring.py`, and set `ICP` in `.env` to describe your ideal customer.

## Setup (free)
```bash
git clone https://github.com/yashi-7777/prospect-research-agent && cd prospect-research-agent
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # paste your free Gemini key from https://aistudio.google.com/apikey
```

## Run
```bash
# one company
python -m prospect_agent.cli --company "Parle Products" --website parleproducts.com

# many companies (CSV with columns: company, website)
python -m prospect_agent.cli --input companies_sample.csv --output briefs.csv --delay 20

# Google Sheet shared as "anyone with the link": use its CSV export URL
python -m prospect_agent.cli --input "https://docs.google.com/spreadsheets/d/<ID>/export?format=csv"
```
Output columns: company, website, lead_score, tier, industry, company_summary, cpg_relevance, company_size, decision_makers, recent_news, pain_points, outreach_hook, email_subject, email_body, sources, error. Rows are sorted best lead first; the CSV opens directly in Google Sheets or Excel.

## Tests and current status
```bash
pytest -q
```
The 8 unit tests cover JSON parsing, scoring, tiers, retries, error handling and CSV in/out, with the research step mocked. **A live end-to-end run needs your own Gemini key and had not been run when this was written**; check a few briefs by hand before relying on them. The model can be wrong or find little on small companies, so treat the output as a starting point and verify decision-makers and news before emailing anyone. Respect each website's terms and send outreach in line with applicable email rules.

## Notes
- Free-tier rate limits are real: keep `--delay` at 15-20 s and batches small.
- Drafts are never sent automatically.
- License: Apache-2.0 (same as GPT Researcher).
