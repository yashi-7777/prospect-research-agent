"""Research one company with GPT Researcher and return a scored prospect brief."""
from __future__ import annotations

import asyncio

from .config import apply_free_defaults, get_icp, load_env
from .prompts import BRIEF_PROMPT
from .scoring import build_brief


async def _run_researcher(query: str, prompt: str) -> tuple[str, list[str]]:
    """Calls GPT Researcher (imported lazily so tests can run without it)."""
    from gpt_researcher import GPTResearcher

    researcher = GPTResearcher(query=query, report_type="custom_report", verbose=False)
    await researcher.conduct_research()
    reply = await researcher.write_report(custom_prompt=prompt)
    return reply, list(researcher.get_source_urls())


async def research_prospect(company: str, website: str = "", retries: int = 2, mode: str = "lite") -> dict:
    """Return a brief dict. Never raises: failures come back in the 'error' key.

    mode='lite' needs no API key (rules); mode='ai' uses GPT Researcher + an LLM key.
    """
    load_env()
    if mode == "lite":
        from .lite import research_prospect_lite_async

        return await research_prospect_lite_async(company, website)
    apply_free_defaults()
    site_hint = f"(website: {website})" if website else ""
    query = (
        f"{company} {website} company overview products distribution channels "
        "leadership recent news"
    ).strip()
    prompt = BRIEF_PROMPT.format(company=company, site_hint=site_hint, icp=get_icp())

    result = {"company": company, "website": website, "error": ""}
    for attempt in range(retries + 1):
        try:
            reply, sources = await _run_researcher(query, prompt)
            result.update(build_brief(reply))
            result["sources"] = sources[:8]
            return result
        except Exception as exc:  # network, rate limit, bad JSON ...
            result["error"] = f"{type(exc).__name__}: {exc}"[:300]
            if attempt < retries:
                await asyncio.sleep(10 * (attempt + 1))  # back off for free-tier limits
    return result
