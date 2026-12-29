# Claude Skills (structure, honestly)

Three reusable **prompt skills** in the Claude Skills folder format:
`skills/<name>/SKILL.md` with YAML frontmatter (`name`, `description`)
plus workflow, strict-JSON output format and rules.

- `interview-skill-gap` — resume vs JD gap analysis + study plan
- `mock-answer-evaluator` — 0–100 answer scoring with one fix
- `dsa-question-generator` — pattern-first DSA/Python practice sets

**Honest scope:** these are skill *definitions* (instructions any LLM can
follow). This project does **not** call the paid Claude API; at runtime the
same prompts are executed by the free LLM chain (Groq/Gemini/OpenRouter/
Ollama) or mock mode. `backend/skills_loader.py` parses and lists them, and
`GET /api/skills` exposes them. To use them in Claude itself, copy a skill
folder into your Claude skills directory.
