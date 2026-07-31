# AI Content Marketing Crew

A **5-agent CrewAI pipeline** that turns a *topic idea* into a *publish-ready, SEO-aware article*,
with a deterministic verification layer so the output is grounded and the loop always converges.

```
Topic  →  [Trend Researcher]  →  [SEO Analyst]  →  [Strategist]  →  [Writer]  →  [Editor-in-Chief]
              angles+gaps         keywords+intent     H1/H2/H3 skeleton   full draft      APPROVE / REVISION
                       ▲________________________ code-verified OBJECTIVE REPORT ________________________│
```

## What makes it robust (architecture decisions)
- **Code verifies, LLM judges.** Objective checks (primary keyword in H1/intro, meta title/description
  length+presence, citation advisory) run in `utils/validators.py` as **deterministic Python** — no LLM,
  no hallucination. The Editor is told to *trust* this OBJECTIVE REPORT and only judge semantics
  (structure, depth, evidence quality, tone). This removes the #1 cause of revision death-loops.
- **Bounded, converging feedback loop** (`workflows/content_pipeline.py`) with 5 guards:
  (1) `MAX_EDITOR_LOOPS` cap, (2) convergence-stop (same issues repeated → stop), (3) circuit-breaker
  (same route twice → escalate upstream), (4) code-driven objective fixes injected into the Writer,
  (5) soft-override (subjective notes never block publishing). Infinite loops are *structurally impossible*.
- **Double-gate publish decision:** `final_article.md` is marked publish-ready only when **code objective
  PASS *and* editor semantic PASS**. If the Editor wrongly approves while code sees a miss, code overrides
  and flags it — so a flawed piece is never silently shipped.
- **Per-agent provider routing** (`config/llm.py`): each agent reads its own `*_MODEL`/`*_KEY` from `.env`,
  so load spreads across accounts/providers (set 5 keys, or point agents at Groq/Gemini/`:free`).
- **Right-sized, no dead code:** only modules the pipeline uses. Paid-only tools (Serper/Ahrefs), vector
  memory, pydantic schemas and unit tests are intentionally deferred to Phase-2 (documented, not stubbed).

## Agent roster
| # | Agent | Tools | Owns |
|---|-------|-------|------|
| 1 | Trend Researcher | web/news/social/scraper | trending angles + content gaps + cited evidence |
| 2 | SEO Analyst | keyword/serp/web | natural keywords + intent + difficulty |
| 3 | Strategist | web | H1/H2/H3 skeleton, keyword↔heading mapping |
| 4 | Writer | scraper | full draft, inline `[Source:]` citations, meta block |
| 5 | Editor-in-Chief | web/scraper | semantic QA + managerial revision notes / APPROVE |

## Setup
```bash
python -m venv .venv            # Python 3.11–3.13 recommended
.venv\Scripts\Activate          # Windows
pip install -r requirements.txt
copy .env.example .env          # add OPENROUTER_API_KEY (+ optional per-agent keys)
python check_keys.py            # verify every agent's key/model responds (5x ✅)
```

## Run
```bash
python app.py                          # default topic
python app.py "your niche topic here"  # custom topic
```
Outputs land in `output/` → `research.md`, `seo.md`, `outline.md`, `draft.md`,
`editor_review.md`, **`final_article.md`**, and `logs/run.log`.

## Demo tip
For the most reliable first-pass demo, use a focused 2–4 word niche (e.g. `E20 fuel efficiency`,
`AI marketing tools for SMB`) rather than a long sentence — the SEO agent then produces the cleanest
keywords. The pipeline self-corrects via the revision loop regardless, but a tight seed = faster convergence.

## Honest guarantee
No LLM pipeline is 100% deterministic. What *is* guaranteed here: the pipeline **never crashes and never
infinite-loops** (bounded by the 5 guards), it **always saves a usable artifact**, and in the common case it
converges to a publish-ready article in **1–2 revisions** because the hard constraints are enforced by code,
not by an LLM that can hallucinate. A remaining hard note after the cap is a genuine human-review point,
surfaced honestly in `final_article.md` rather than hidden.