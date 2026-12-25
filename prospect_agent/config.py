"""Free-tier defaults: Gemini (free API key) + DuckDuckGo (no key needed).

Anything you already set in the environment / .env is left untouched.
"""
import os

FREE_DEFAULTS = {
    "RETRIEVER": "duckduckgo",
    "FAST_LLM": "google_genai:gemini-3.5-flash-lite",
    "SMART_LLM": "google_genai:gemini-3.8-flash",
    "STRATEGIC_LLM": "google_genai:gemini-3.8-flash",
    "EMBEDDING": "google_genai:models/gemini-embedding-2",
    # keep each research run small so the free-tier rate limits are not hit
    "MAX_SEARCH_RESULTS_PER_QUERY": "4",
    "MAX_ITERATIONS": "2",
}

# Ideal customer profile used for scoring. Override with the ICP env var.
DEFAULT_ICP = (
    "B2B technology vendor selling AI + eB2B ordering/sales-uplift software to "
    "CPG / FMCG manufacturers and distributors that sell through large "
    "retailer and distributor networks"
)


def load_env(env_file: str = ".env") -> None:
    try:
        from dotenv import load_dotenv

        load_dotenv(env_file)
    except ImportError:  # python-dotenv is optional
        pass


def apply_free_defaults() -> None:
    for key, value in FREE_DEFAULTS.items():
        os.environ.setdefault(key, value)


def get_icp() -> str:
    return os.environ.get("ICP", DEFAULT_ICP)
