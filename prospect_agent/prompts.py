BRIEF_PROMPT = """You are a B2B sales researcher. Using ONLY the research context
provided, write a prospect brief about the company "{company}" {site_hint}.

Our ideal customer profile (ICP): {icp}

Return ONLY one valid JSON object (no markdown fences, no commentary) with
exactly these keys:
{{
  "industry": "short industry / segment label",
  "company_summary": "2 sentences, what they make or sell and where",
  "cpg_relevance": "1-2 sentences on how relevant the company is to CPG/FMCG",
  "company_size": "headcount / revenue / footprint if the sources say so, else 'unknown'",
  "decision_makers": ["Name - Title", "..."],
  "recent_news": ["one short line per item, max 3"],
  "pain_points": ["likely sales / distribution pain points, max 3"],
  "outreach_hook": "one sentence we can open a cold email with, tied to a real fact above",
  "scores": {{
    "cpg_fit": 0-10,
    "scale": 0-10,
    "digital_gap": 0-10,
    "buying_signal": 0-10
  }},
  "email_subject": "max 8 words",
  "email_body": "90-120 words, plain text, personalised with the hook, one clear ask for a 15-minute call, no hype, no invented numbers"
}}

Rules: never invent names, numbers or news. If the sources do not say it, use
"unknown" or an empty list. Score honestly: 0 = no evidence, 10 = strong evidence.
"""
