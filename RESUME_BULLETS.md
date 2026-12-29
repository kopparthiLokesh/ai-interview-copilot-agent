# Resume entry — AI Interview Copilot Agent

**Format (Lokesh rule):** `Project Name — Tech | [GitHub ↗]`
Create the GitHub repo first (suggested name: `ai-interview-copilot-agent`),
then link: https://github.com/kopparthiLokesh/ai-interview-copilot-agent
(Do not put the link on a resume until the repo is actually pushed.)

## Pick 2 bullets (Google XYZ: Accomplished X, measured by Y, by doing Z)

- Built a multi-agent AI Interview Copilot (Analyzer/Question/Evaluator agents
  + orchestrator) that scores resume–JD skill match and generates targeted
  DSA/Python/AI questions, covering 19 tracked skills across Claude/prompt
  engineering, Agentic AI/MCP, ML/DL, vector databases and DSA, by combining
  a skill-taxonomy analyzer with explainable logistic scoring in Python/FastAPI.
- Implemented RAG semantic search (TF-IDF embeddings, cosine similarity,
  pgvector-ready PostgreSQL schema), a real MCP stdio JSON-RPC server
  (analyze_skill_gap, search_questions, score_answer), 3 Claude-Skills-style
  prompt skills (SKILL.md), trained ML/DL answer classifiers (TF-IDF +
  LogisticRegression and MLP neural net, scikit-learn), a CSV→clean→SQLite
  warehouse ETL with SQL analytics, and a tested DSA module (binary search,
  BFS/DFS, heap top-k, DP), verified by 17 unit tests; runs free via
  Groq/Gemini/OpenRouter/Ollama or offline mock mode.

## Short version (if space is tight)

- AI Interview Copilot Agent — Python, FastAPI, Multi-Agent, MCP Tools, RAG,
  PostgreSQL/pgvector | [GitHub ↗]
  - Multi-agent skill-gap analysis + question generation + answer scoring
    (0–100) from resume + JD; MCP stdio server, SKILL.md prompt skills,
    ML/DL classifiers, ETL warehouse, DSA module; runs free:
    Groq/Gemini/OpenRouter/Ollama or offline mock mode.

## 30-second interview pitch

"One project covering the JD: paste resume + JD, three agents analyze skill
gaps, retrieve questions with TF-IDF RAG (pgvector-ready schema), and score
practice answers. It has a real MCP stdio server, three SKILL.md prompt
skills, trained logistic-regression and MLP neural-net answer classifiers,
a CSV-to-warehouse ETL, and a tested DSA module. It runs without a paid key
— free Groq/Gemini/OpenRouter APIs or local Ollama, mock fallback. Honest
limits: ML data is small and synthetic, embeddings are TF-IDF not neural."

## Keywords this project honestly supports

Claude Skills (SKILL.md prompt skills), prompt engineering, context
engineering, LLM, Agentic AI, multi-agent systems, MCP server (stdio
JSON-RPC), RAG, embeddings, vector database, pgvector, PostgreSQL, SQL,
data engineering (ETL pipeline + warehouse), machine learning (TF-IDF +
logistic regression), deep learning (MLP neural net, scikit-learn), Python,
FastAPI, DSA (binary search/BFS/DFS/heap/DP), REST APIs.

Do NOT claim from this project alone: paid Claude API usage, neural
embeddings, large-scale/production DL, ML accuracy on real candidate data
(training set is small and synthetic) — see README honest scope.
