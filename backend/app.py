"""FastAPI backend. Run: uvicorn backend.app:app --reload  (from project root)"""
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel

from .agents import Orchestrator
from .llm import build_context, generate, provider_status
from .mcp_tools import TOOLS, call_tool
from .question_bank import QUESTIONS
from .skills_loader import load_skills

app = FastAPI(title="AI Interview Copilot Agent", version="1.0")
orch = Orchestrator()
FRONTEND = Path(__file__).resolve().parent.parent / "frontend" / "index.html"


class AnalyzeIn(BaseModel):
    resume: str
    jd: str
    n_questions: int = 6


class EvaluateIn(BaseModel):
    question_id: str
    answer: str


class ToolCallIn(BaseModel):
    name: str
    arguments: dict = {}


@app.get("/")
def home():
    return FileResponse(FRONTEND)


@app.get("/health")
def health():
    return {"status": "ok", "mode": "free APIs + mock fallback (no paid key)",
            "llm_providers": provider_status(), "questions": len(QUESTIONS)}


@app.post("/api/analyze")
def analyze(body: AnalyzeIn):
    result = orch.analyze(body.resume, body.jd, body.n_questions)
    context = build_context(body.resume, body.jd, result["retrieved_context"])
    result["llm_coach"] = generate(
        "Given this context, give 3 interview-prep actions as JSON.\n" + context)
    return result


@app.get("/api/questions")
def questions(skill: str = ""):
    return {"questions": [q for q in QUESTIONS if not skill or q["skill"] == skill]}


@app.post("/api/evaluate")
def evaluate(body: EvaluateIn):
    return orch.evaluate(body.question_id, body.answer)


@app.get("/api/search")
def search(q: str, k: int = 5):
    return call_tool("search_questions", {"query": q, "k": k})


@app.get("/api/tools")
def tools():
    return {"tools": TOOLS}  # MCP-style tool schemas


@app.post("/api/tools/call")
def tools_call(body: ToolCallIn):
    return call_tool(body.name, body.arguments)

@app.get("/api/skills")
def skills():
    """Claude-Skills-style prompt skills (skills/*/SKILL.md)."""
    return {"skills": [{k: v for k, v in s.items() if k != "instructions"}
                       for s in load_skills()]}
