[Uploading README (1).md…]()
<div align="center">

# 🤖 AI Interview Copilot Agent

### Resume + Job Description → Skill-Gap Analysis → Targeted Questions → Scored Practice Answers

A **multi-agent AI system** that helps candidates prepare for AI/ML interviews — built to demonstrate, in one runnable project: **Agentic AI, MCP, LLM & Context Engineering, Claude Skills, ML/Deep Learning, Data Engineering, Vector Databases, and DSA/Python**.

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![MCP](https://img.shields.io/badge/MCP-Model_Context_Protocol-6C3CE9?style=for-the-badge)](https://modelcontextprotocol.io/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-ML_%2B_DL-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-pgvector-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![Free APIs](https://img.shields.io/badge/LLM-Free_APIs_Only-2EA44F?style=for-the-badge)](#-free-llm-setup-optional)
[![Tests](https://img.shields.io/badge/Tests-17_Passing-brightgreen?style=for-the-badge)](#-testing)

**[Live Demo Flow](#-demo) · [Features](#-features) · [Architecture](#-architecture) · [Quick Start](#-quick-start-one-click) · [API](#-api-reference) · [Honest Scope](#-honest-scope)**

</div>

---

## 📌 Problem

Candidates applying for AI/ML roles don't know **which skills they're missing for a specific job description**, what questions they'll face, or how good their answers are. Generic preparation wastes time.

**AI Interview Copilot** solves this: paste your resume and a job description, and a team of AI agents instantly returns your match score, skill gaps, a study plan, targeted interview questions, and scores your practice answers with feedback.

## 🎬 Demo

> 📸 **Screenshots** — add your screenshots to a `docs/` folder and uncomment:
>
> <!-- ![Dashboard](docs/dashboard.png) -->
> <!-- ![Skill Gap Analysis](docs/analysis.png) -->
> <!-- ![Practice Answer Scoring](docs/practice.png) -->

| Step | What happens | Sample result |
|---|---|---|
| 1️⃣ Paste resume + JD | Analyzer agent extracts & matches skills | — |
| 2️⃣ Click **Analyze** | Match score, matched skills, gaps, study plan | **72/100** · 60% coverage |
| 3️⃣ Get questions | Gap-skill questions first, RAG fills the rest | DSA, DL, DB, MCP questions |
| 4️⃣ Practice answer | Evaluator scores keywords, example, complexity | **92/100** with feedback |

## ✨ Features

| Area | What's implemented |
|---|---|
| 🧠 **Agentic AI** | 3 specialized agents — **Analyzer → Question → Evaluator** — coordinated by an Orchestrator via structured JSON state |
| 🔌 **MCP** | Real **Model Context Protocol** server over stdio (JSON-RPC 2.0): `initialize`, `tools/list`, `tools/call`, `ping` |
| 💬 **LLM + Context Engineering** | Strict-JSON system prompts, priority context packing (JD > retrieved docs > resume) under a token budget |
| 🆓 **Free LLM chain** | **Groq → Gemini → OpenRouter (`:free`) → Ollama (local) → deterministic mock** — zero paid APIs, demo never breaks |
| 🎯 **Claude Skills** | 3 reusable prompt skills (`SKILL.md` with frontmatter, workflow, strict-JSON output) |
| 🔍 **RAG / Vector Search** | TF-IDF embeddings + cosine similarity, pgvector-ready interface (`vector(384)`, HNSW index) |
| 📊 **ML + Deep Learning** | Trained **Logistic Regression** (ML) + **MLP Neural Network** (DL) classifying answers strong/weak |
| 🛠️ **Data Engineering** | ETL pipeline: messy CSV → clean/dedupe → SQLite warehouse (`dim_skill`, `fact_attempt`) → SQL analytics |
| 🗄️ **Database Architecture** | PostgreSQL schema for candidates, JDs, questions + embeddings, analyses, attempts |
| 🧮 **DSA + Python** | Binary search, BFS/DFS, heap top-k, coin-change DP, sliding window, two-sum — with complexity notes & tests |
| ⚡ **One-click automation** | `run_all.bat` / `run_all.sh` — setup, tests, demo, ML training, ETL, MCP check, web app |
| 🐳 **Docker** | `docker compose up --build` — no local Python needed |

## 🏗️ Architecture

```mermaid
flowchart TD
    U[👤 User<br/>Resume + Job Description] --> FE[🌐 Frontend<br/>Single-page UI]
    FE --> API[⚡ FastAPI Backend]

    API --> ORCH[🎛️ Orchestrator<br/>Structured JSON State]

    ORCH --> A1[🔎 Analyzer Agent<br/>Skill taxonomy · Gap analysis<br/>Logistic match score]
    ORCH --> A2[❓ Question Agent<br/>Gap-first questions<br/>RAG retrieval]
    ORCH --> A3[✅ Evaluator Agent<br/>Keyword coverage · Example<br/>Complexity → Score 0–100]

    A2 --> RAG[(🔍 RAG Vector Search<br/>TF-IDF + Cosine<br/>pgvector-ready)]
    RAG --> QB[📚 Question Bank<br/>20 DSA / AI / ML / DB]

    ORCH --> LLM[💬 Free LLM Chain<br/>Groq → Gemini → OpenRouter<br/>→ Ollama → Mock]
    ORCH --> SKILLS[🎯 Claude Skills<br/>3 × SKILL.md prompt skills]

    API --> MCP[🔌 MCP Server<br/>stdio · JSON-RPC 2.0<br/>3 tools]
    API --> ML[📊 ML / DL Models<br/>Logistic Regression + MLP]
    API --> ETL[🛠️ ETL Pipeline<br/>CSV → Clean → Warehouse<br/>→ SQL Analytics]

    ETL --> DB[(🗄️ SQLite / PostgreSQL<br/>dim_skill · fact_attempt)]
    RAG -.production.-> PG[(🐘 PostgreSQL + pgvector<br/>vector 384 · HNSW)]

    style U fill:#1f6feb,color:#fff
    style ORCH fill:#6C3CE9,color:#fff
    style LLM fill:#2EA44F,color:#fff
    style MCP fill:#8957e5,color:#fff
```

## 🚀 Quick Start (One Click)

> **Requirement:** stable **Python 3.12** (3.11/3.10 also work).
> ⚠️ Do **not** use a Python 3.15 alpha build — pip/scikit-learn break on it.
> Windows: tick *"Add python.exe to PATH"* during install.

### Windows

```bat
:: 1. Unzip the project and open the inner folder
cd ai-interview-copilot-agent

:: 2. Run EVERYTHING automatically
.\run_all.bat
```

### Mac / Linux

```bash
cd ai-interview-copilot-agent
chmod +x run_all.sh
./run_all.sh
```

**`run_all` automatically does all 7 steps:**

| Step | Action |
|---|---|
| 1/7 | Setup — creates `.venv`, installs packages, copies `.env` |
| 2/7 | Runs the test suite |
| 3/7 | Runs the demo analysis |
| 4/7 | Trains the ML/DL models |
| 5/7 | Runs the ETL pipeline |
| 6/7 | Verifies the MCP server |
| 7/7 | Starts the web app & opens **http://127.0.0.1:8000** |

Press `Ctrl+C` in the terminal to stop. `ALL CHECKS PASS` = everything works ✅

### Docker (optional)

```bash
docker compose up --build
# open http://127.0.0.1:8000
```

### Manual commands

```bash
python3 run_demo.py                          # zero-dependency demo
python3 -m unittest discover -s tests -v     # tests
pip install -r requirements.txt
uvicorn backend.app:app --reload             # web app + /docs
python3 -m backend.ml_model                  # train ML/DL
python3 -m data_engineering.etl              # ETL pipeline
python3 mcp_server.py                        # MCP server (stdio)
```

## 🆓 Free LLM Setup (Optional)

No API key is required — **mock mode works fully offline**. For live LLM coaching, add **any one** free key:

| Priority | Provider | Get a free key | Default model |
|---|---|---|---|
| 1 | **Groq** ⚡ fastest | [console.groq.com/keys](https://console.groq.com/keys) | `llama-3.3-70b-versatile` |
| 2 | **Google Gemini** | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) | `gemini-2.5-flash` |
| 3 | **OpenRouter** | [openrouter.ai/keys](https://openrouter.ai/keys) | `meta-llama/llama-3.3-70b-instruct:free` |
| 4 | **Ollama** (local) | [ollama.com](https://ollama.com) → `ollama pull llama3.2` | `llama3.2` |
| 5 | **Mock / demo** | nothing needed | deterministic, offline |

```bash
cp .env.example .env     # paste ONE free key, e.g. GROQ_API_KEY=...
curl http://127.0.0.1:8000/health   # see which providers are configured
```

> 🔒 Never commit `.env` — it's already in `.gitignore`.
> If a free tier rate-limits, the chain falls through automatically to the next provider, ending at mock mode.

## 🔌 MCP Server

A real [Model Context Protocol](https://modelcontextprotocol.io/) server exposing 3 tools to any MCP client (Claude Desktop, Cursor, etc.):

| Tool | Description |
|---|---|
| `analyze_skill_gap` | Resume + JD → score, matched/gap skills, study plan |
| `search_questions` | Semantic search over the interview question bank |
| `score_answer` | Score a practice answer with feedback |

```json
{
  "mcpServers": {
    "interview-copilot": {
      "command": "python3",
      "args": ["/path/to/ai-interview-copilot-agent/mcp_server.py"]
    }
  }
}
```

## 🎯 Claude Skills

Reusable prompt skills following the Claude Skills structure — each with YAML frontmatter, a workflow, and strict-JSON output rules, executed by the free LLM chain:

```
skills/
├── interview-skill-gap/SKILL.md       # resume vs JD gap analysis
├── mock-answer-evaluator/SKILL.md     # answer scoring + feedback
└── dsa-question-generator/SKILL.md    # targeted DSA questions
```

Exposed via `GET /api/skills`.

## 📊 ML / Deep Learning

- **ML:** TF-IDF + Logistic Regression
- **DL:** TF-IDF + MLPClassifier neural network (scikit-learn, CPU)
- Full pipeline: train → stratified held-out evaluation → predict
- Dataset: 240 labelled rows (`sample_data/ml_training.csv`)

```bash
python3 -m backend.ml_model
```

## 🛠️ Data Engineering (ETL)

```
messy CSV ──► clean (dedupe · drop missing · clamp scores · normalize skills)
          ──► SQLite warehouse (dim_skill + fact_attempt)
          ──► SQL analytics (avg score per skill, weakest skill first)
```

PostgreSQL DDL included in `database/etl_postgres.sql`. Run: `python3 -m data_engineering.etl` (stdlib only).

## 🧮 DSA Module

Reference implementations with time/space complexity notes and unit tests (`backend/dsa.py`):

`binary_search` · `bfs` · `dfs` · `top_k_heap` · `coin_change_dp` · `longest_substring_sliding_window` · `two_sum`

## 📡 API Reference

| Endpoint | Description |
|---|---|
| `GET /` | Single-page frontend |
| `GET /health` | Status + configured free LLM providers |
| `POST /api/analyze` | `{resume, jd}` → score, gaps, study plan, questions |
| `POST /api/evaluate` | `{question_id, answer}` → score + feedback |
| `GET /api/questions?skill=dsa` | Question bank |
| `GET /api/search?q=pgvector` | RAG semantic search |
| `GET /api/tools` · `POST /api/tools/call` | MCP tool schemas + invocation |
| `GET /api/skills` | Claude-Skills-style prompt skills |
| `GET /docs` | Interactive Swagger API docs |

## 📁 Project Structure

```
ai-interview-copilot-agent/
├── backend/
│   ├── agents.py          # Analyzer · Question · Evaluator · Orchestrator
│   ├── llm.py             # Free LLM chain + prompt/context engineering
│   ├── rag.py             # TF-IDF vector search (pgvector-ready)
│   ├── scoring.py         # Explainable logistic scoring
│   ├── ml_model.py        # ML (LogReg) + DL (MLP) training pipeline
│   ├── dsa.py             # DSA algorithms + complexity notes
│   ├── mcp_tools.py       # MCP tool definitions
│   ├── skills_loader.py   # Claude Skills loader
│   ├── question_bank.py   # 20 interview questions + keywords
│   └── app.py             # FastAPI application
├── skills/                # 3 × SKILL.md prompt skills
├── data_engineering/      # ETL pipeline
├── database/              # PostgreSQL + pgvector schema
├── frontend/              # Single-page UI (no build step)
├── sample_data/           # Sample resume, JD, ML training data
├── tests/                 # 17 unit tests
├── mcp_server.py          # Real MCP server (stdio JSON-RPC)
├── run_all.bat / .sh      # ⭐ One-click full automation
├── push_github.bat / .sh  # Automated GitHub push (no credentials stored)
├── setup.bat / run.bat    # Windows one-click
├── Dockerfile · docker-compose.yml
└── run_demo.py · RESUME_BULLETS.md · .env.example
```

## 🧪 Testing

```bash
python3 -m unittest discover -s tests -v
# Ran 17 tests — OK ✅
```

Covers: agents, RAG retrieval, scoring, free-provider fallback chain, MCP tools + stdio lifecycle, Claude Skills loading, DSA algorithms, ETL pipeline, ML/DL train-evaluate-predict.

## ⚖️ Honest Scope

Built honestly with free tools — here's exactly what is and isn't production-grade:

| ✅ Implemented | ⚠️ Demo-grade / next step |
|---|---|
| Multi-agent system with structured state | TF-IDF embeddings → upgrade to sentence embeddings + pgvector |
| Real MCP stdio server (JSON-RPC 2.0) | ML data is synthetic/templated → train on real attempts |
| Claude Skills *structure* (prompt skills) | No paid Claude API — skills run on the free LLM chain |
| Trained ML + DL (MLP) models | Small DL model, not a transformer/PyTorch network |
| CSV → warehouse ETL + SQL analytics | SQLite locally → PostgreSQL DDL provided for production |
| Free LLM fallback chain + mock mode | Add auth, PDF resume parsing, persistence |

## 💼 Resume Pitch

> **AI Interview Copilot Agent** — Python, FastAPI, Multi-Agent Systems, MCP, RAG, scikit-learn | [GitHub ↗](https://github.com/kopparthiLokesh/ai-interview-copilot-agent)
> - Built a multi-agent system (Analyzer, Question, Evaluator) that scores resume–JD match, detects skill gaps, and generates targeted interview questions using RAG retrieval over a curated question bank.
> - Implemented a real MCP server, Claude-Skills-style prompt skills, ML/DL answer classification, and an ETL pipeline — running 100% on free LLM APIs (Groq/Gemini/OpenRouter/Ollama) with automatic fallback.

**30-second pitch:** *"I built an AI Interview Copilot that takes a resume and job description, runs three agents to find skill gaps, retrieves targeted questions with RAG, and scores practice answers. It exposes its tools through a real MCP server, uses Claude-Skills-style prompt skills, trains ML and neural-network models for answer classification, and runs entirely on free LLM APIs with fallback — one script sets up, tests, trains, and launches everything."*

## 🗺️ Roadmap

- [ ] Sentence embeddings + live pgvector search
- [ ] PDF/DOCX resume parsing
- [ ] Train ML models on real user attempts
- [ ] User accounts + attempt history dashboard
- [ ] Voice mock interviews

## 👨‍💻 Author

**Kopparthi Lokesh** — B.Tech CSE (AI & ML)

[![GitHub](https://img.shields.io/badge/GitHub-kopparthiLokesh-181717?style=for-the-badge&logo=github)](https://github.com/kopparthiLokesh)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-kopparthilokesh-0A66C2?style=for-the-badge&logo=linkedin)](https://www.linkedin.com/in/kopparthilokesh)

---

<div align="center">

⭐ **If this project helped you, consider giving it a star!** ⭐

*Built with Python, FastAPI, and free AI APIs — no paid keys required.*

</div>
