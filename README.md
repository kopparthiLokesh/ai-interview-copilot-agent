# AI Interview Copilot Agent

Upload/paste a **resume + job description** → a **multi-agent system** finds your
skill gaps, generates targeted interview questions, and scores your practice
answers. Built to cover, in one small project: Claude AI & Skills, advanced
prompt/context engineering, Agentic AI + MCP, ML/DL, database/data-engineering/
vector databases, and DSA/Python.

**Runs 100% free — no paid API key.** Live LLM coaching uses free tiers
only, in this fallback chain: **Groq → Gemini → OpenRouter (`:free` models)
→ Ollama (local) → deterministic mock**. If a free tier throttles or no key
is set, it falls through automatically, so the demo never breaks.

## Bro, okka script chaalu — FULL AUTOMATE (Telugu-English simple)

Process antha automate chesa. Nuvvu cheyalsindi inthena:

**Windows:** folder open chesi **`run_all.bat`** double-click chey.
**Mac/Linux:** terminal lo `chmod +x run_all.sh push_github.sh` okasari,
tarvata `./run_all.sh`

Script automatic ga chestundi:
1. Setup — venv + packages install (first time matrame)
2. Tests run chestundi
3. Demo run chestundi
4. ML model train chestundi
5. ETL pipeline run chestundi
6. MCP server check chestundi
7. Web app start chesi browser open chestundi — http://127.0.0.1:8000

Browser lo resume + JD paste chesi **Analyze** click chey, questions ki
answers ichi **Evaluate** chey. Stop cheyadaniki black window lo `Ctrl+C`.
`ALL CHECKS PASS` vasthe antha perfect. Edaina `PROBLEM` vasthe aa step
error paina kanipistundi, screenshot teesi adugu, fix chestam.
Stable Python 3.12 kavali (3.11/3.10 kuda ok; 3.15 alpha vaddu - pip break avuthundi. python.org, Windows lo "Add to PATH" tick chey). Script automatic ga `py -3.12` select chestundi, patha alpha `.venv` unte delete chesi recreate chestundi.
API key avasaram ledu — free mock mode lo kuda run avuthundi.
Free Groq key vunte `.env` lo `GROQ_API_KEY=` tarvata paste chey, inka better.

**GitHub ki push cheyadaniki (automate):**
1. github.com lo **empty repo** create chey — peru `ai-interview-copilot-agent`,
   README tick cheyaku
2. Windows: **`push_github.bat`** double-click chey /
   Mac-Linux: `./push_github.sh`
3. Repo URL paste chey — init, add, commit, push antha script chestundi
4. Login adigithe browser lo login chey. Script password/token save cheyadu,
   `.env` (nee keys) push avvadu, safe.

Push ayyaka repo link resume lo pettu.

## Run it — one click (automated)

You only need **stable Python 3.12** installed (3.11/3.10 also work; do NOT use a 3.15 alpha build - pip/scikit-learn break on it. The Windows scripts auto-select `py -3.12` first and recreate a `.venv` made with an unsupported Python)
(https://www.python.org/downloads/ — on Windows tick
"Add python.exe to PATH"). Everything else is automated: virtual
environment, dependency install, `.env` creation, server start, and
opening your browser.

**Windows**

1. Double-click **`setup.bat`** (first time only — wait for "Setup done")
2. Double-click **`run.bat`**
3. Your browser opens http://127.0.0.1:8000 automatically.
   Keep the black window open while using the app; press `Ctrl+C` to stop.

**Mac / Linux**

```bash
chmod +x setup.sh run.sh   # first time only
./setup.sh                 # first time only
./run.sh                   # every time after that
# browser opens http://127.0.0.1:8000 automatically; Ctrl+C to stop
```

Forgot setup? No problem — `run.bat` / `./run.sh` detects a missing
setup and runs it for you automatically. After the first time, just
run the run script.

Optional tweaks: `PORT=8001 ./run.sh` uses another port;
`NO_BROWSER=1 ./run.sh` does not open the browser
(on Windows: `set PORT=8001` / `set NO_BROWSER=1` before `run.bat`).

**Docker (optional, no local Python needed)**

```bash
docker compose up --build
# open http://127.0.0.1:8000   (Ctrl+C to stop)
```

**Manual / demo commands** (if you prefer doing it yourself)

```bash
# Zero-dependency demo (Python 3.10+, nothing to install)
python3 run_demo.py

# Tests
python3 -m unittest discover -s tests -v

# Web app by hand
pip install -r requirements.txt
uvicorn backend.app:app --reload
# open http://127.0.0.1:8000   (API docs: /docs)
```

## Free LLM setup (optional, pick any one)

| Priority | Provider | Free key / install | Default model |
|---|---|---|---|
| 1 | **Groq** (fastest) | https://console.groq.com/keys | `llama-3.3-70b-versatile` |
| 2 | **Google Gemini** | https://aistudio.google.com/apikey | `gemini-2.5-flash` |
| 3 | **OpenRouter** | https://openrouter.ai/keys | `meta-llama/llama-3.3-70b-instruct:free` |
| 4 | **Ollama** (local, offline) | https://ollama.com → `ollama pull llama3.2` | `llama3.2` |
| 5 | Mock/demo | nothing | deterministic, offline |

```bash
cp .env.example .env     # fill ONE free key, e.g. GROQ_API_KEY=...
uvicorn backend.app:app --reload
# check what is configured:  curl http://127.0.0.1:8000/health
```

Notes: OpenRouter models must keep the `:free` suffix (the free list rotates —
check https://openrouter.ai/models?q=:free and set `OPENROUTER_MODEL`).
Ollama needs `OLLAMA_ENABLED=1` in `.env`. Force one provider with
`LLM_PROVIDER=groq|gemini|openrouter|ollama|mock`. Free-tier limits change;
the fallback chain + mock mode absorb throttling. Never commit `.env`.

## How it works

```
Resume + JD
   │
   ▼
┌─────────────┐   skill taxonomy match, gap analysis,
│ Analyzer    │   logistic (sigmoid) match score
│ Agent       │──────────────┐
└─────────────┘              ▼
┌─────────────┐   gap-skill questions first, then
│ Question    │   TF-IDF RAG retrieval over question bank
│ Agent       │──────────────┐
└─────────────┘              ▼
┌─────────────┐   keyword coverage + example + complexity
│ Evaluator   │   → answer score 0–100 with feedback
│ Agent       │
└─────────────┘
Orchestrator coordinates agents via structured JSON state.
MCP tools (name + description + inputSchema, also served by real MCP stdio
server mcp_server.py): analyze_skill_gap,
search_questions, score_answer  →  GET /api/tools, POST /api/tools/call
```

- **Prompt/context engineering + free LLM chain** (`backend/llm.py`): system
  prompt forcing strict JSON; context packing with priority JD > retrieved
  docs > resume under a token budget. All providers (Groq/Gemini/OpenRouter/
  Ollama) share one OpenAI-compatible helper; failures fall through to mock.
- **RAG / vector search** (`backend/rag.py`): pure-Python TF-IDF embeddings +
  cosine similarity. Same `search(query, k)` interface swaps to **pgvector**
  in production (`database/schema.sql`: `vector(384)`, HNSW index, `<=>` query).
- **ML-like scoring** (`backend/scoring.py`): explainable logistic model over
  coverage/evidence features — every score can be explained in interview.
- **Claude Skills structure** (`skills/*/SKILL.md`): 3 reusable prompt skills
  (interview-skill-gap, mock-answer-evaluator, dsa-question-generator) with
  frontmatter + workflow + strict-JSON output, loaded by
  `backend/skills_loader.py`, exposed at `GET /api/skills`. Honest scope:
  skill definitions executed by the free LLM chain — **no paid Claude API**.
- **Real ML + DL models** (`backend/ml_model.py`): TF-IDF + LogisticRegression
  (ML) and TF-IDF + MLPClassifier neural net (DL, scikit-learn, CPU) classify
  practice answers strong/weak; full train → held-out evaluate → predict
  pipeline on a checked-in labelled set (`sample_data/ml_training.csv`,
  240 rows built from question-bank keywords — synthetic/templated, so
  held-out accuracy is optimistic; say so in interview).
  Run: `pip install scikit-learn && python3 -m backend.ml_model`
- **Data-engineering ETL** (`data_engineering/etl.py`): messy CSV → clean
  (dedupe, drop missing, clamp scores, normalize skills) → SQLite warehouse
  (`dim_skill` + `fact_attempt`) → SQL analytics (weakest skill first).
  Same warehouse DDL for PostgreSQL in `database/etl_postgres.sql`.
  Run: `python3 -m data_engineering.etl` (stdlib only)
- **DSA module** (`backend/dsa.py`): binary search, BFS/DFS, heap top-k,
  coin-change DP, sliding window, two-sum — each with complexity notes + tests.
- **Real MCP server** (`mcp_server.py`): Model Context Protocol over stdio,
  JSON-RPC 2.0 — `initialize`, `tools/list`, `tools/call`, `ping`.
  Run: `python3 mcp_server.py`; client config:
  `{"mcpServers": {"interview-copilot": {"command": "python3", "args": ["/path/to/mcp_server.py"]}}}`
- **Database** (`database/schema.sql`): PostgreSQL schema for candidates, JDs,
  questions (+embeddings), analyses, answer attempts, plus analytics queries.
- **Question bank** (`backend/question_bank.py`): 20 DSA/Python/AI/ML/DB
  questions with expected-answer keywords.

## API

| Endpoint | What |
|---|---|
| `GET /` | Single-page frontend |
| `GET /health` | Status + which free LLM providers are configured |
| `POST /api/analyze` `{resume, jd}` | Score, matched/gap skills, study plan, questions |
| `POST /api/evaluate` `{question_id, answer}` | Answer score + feedback |
| `GET /api/questions?skill=dsa` | Question bank |
| `GET /api/search?q=pgvector` | RAG semantic search |
| `GET /api/tools` · `POST /api/tools/call` | MCP tool schemas + calls |
| `GET /api/skills` | Claude-Skills-style prompt skills |

## Project structure

```
backend/   agents.py · rag.py · scoring.py · llm.py · mcp_tools.py
           question_bank.py · dsa.py · ml_model.py · skills_loader.py
           app.py (FastAPI)
skills/    interview-skill-gap · mock-answer-evaluator · dsa-question-generator
           (SKILL.md prompt skills)
data_engineering/ etl.py (CSV -> clean -> SQLite warehouse -> analytics)
mcp_server.py  real MCP server (stdio JSON-RPC)
frontend/  index.html (single page, no build step)
database/  schema.sql (PostgreSQL + pgvector)
sample_data/ resume.txt · jd.txt
tests/     test_core.py (stdlib unittest)
run_all.bat · run_all.sh (FULL automation: setup+tests+demo+ML+ETL+MCP+web)
push_github.bat · push_github.sh (GitHub push automate, no credentials stored)
check_mcp.py (MCP server automatic check)
setup.bat · run.bat (Windows one-click) · setup.sh · run.sh (Mac/Linux)
Dockerfile · docker-compose.yml (optional Docker run)
run_demo.py · RESUME_BULLETS.md · .env.example (free keys)
```

## Honest scope / next steps

Implemented honestly, free: Claude Skills *structure* (prompt skills, no paid
Claude API), trained ML (logistic regression) + small DL (MLP neural net)
models on a small synthetic labelled set, CSV→warehouse ETL, DSA reference
module, and a real MCP stdio server. Still demo-grade: TF-IDF (not neural
embeddings), synthetic ML data (not real candidates), SQLite locally
(Postgres DDL provided). Production upgrades: sentence embeddings + pgvector,
training on real attempts, auth + Postgres persistence, PDF resume parsing.
Say exactly this in interview — it shows engineering judgement.

## Author

Kopparthi Lokesh — B.Tech CSE (AI & ML) · github.com/kopparthiLokesh ·
linkedin.com/in/kopparthilokesh
