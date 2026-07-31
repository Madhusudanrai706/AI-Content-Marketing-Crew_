import os
from crewai import LLM
from config.settings import OPENROUTER_API_KEY as _OR_KEY   # also triggers .env load

def _llm_for(prefix: str, temperature: float) -> LLM:
    """One LLM per agent. Reads <PREFIX>_MODEL / <PREFIX>_KEY from .env,
    falling back to DEFAULT_LLM_* then MODEL + OPENROUTER_API_KEY.
    This is what puts each agent on a DIFFERENT key/account (ma'am's ask)."""
    model = os.getenv(f"{prefix}_MODEL") or os.getenv("DEFAULT_LLM_MODEL") or os.getenv("MODEL")
    key   = os.getenv(f"{prefix}_KEY")   or os.getenv("DEFAULT_LLM_KEY")   or _OR_KEY
    if not model or not key:
        raise RuntimeError(
            f"LLM not configured for '{prefix}'. Set {prefix}_MODEL/{prefix}_KEY in .env "
            f"(or DEFAULT_LLM_MODEL, or MODEL + OPENROUTER_API_KEY)."
        )
    return LLM(model=model, api_key=key, temperature=temperature)

# ── 5 agents -> 5 different keys/accounts ──────────────────────────
trend_llm      = _llm_for("TREND",      0.3)
seo_llm        = _llm_for("SEO",        0.3)
strategist_llm = _llm_for("STRATEGIST", 0.3)
writer_llm     = _llm_for("WRITER",     0.3)
editor_llm     = _llm_for("EDITOR",     0.1)   # strict grader -> low temp

llm = trend_llm   # safety alias (koi purana import toote nahi)