# AI Content Marketing Crew

A 5-agent CrewAI pipeline that turns a **topic idea** into a **publish-ready, SEO-aware article**:

`Trend Researcher → SEO Analyst → Content Strategist → Draft Writer → Editor/QA`

Each agent's output is passed to the next via CrewAI `context` chaining, and the Editor can
**reject** the draft and send it back to the Writer (deterministic revision loop in
`workflows/content_pipeline.py`). Every stage is also saved to `output/`.

## Setup