"""MCP-style tool registry: JSON-schema tools an LLM/agent can call.

Mirrors Model Context Protocol design (name + description + inputSchema +
call handler) without needing an MCP server to demo. In production these
same handlers are exposed from an MCP server over stdio/HTTP.
"""
from .agents import Orchestrator
from .question_bank import QUESTIONS
from .rag import TFIDFIndex

_orch = Orchestrator()
_q_index = TFIDFIndex([{"id": q["id"], "text": q["question"] + " " + q["skill"]} for q in QUESTIONS])

TOOLS = [
    {"name": "analyze_skill_gap",
     "description": "Compare resume vs job description; return match score, matched and gap skills.",
     "inputSchema": {"type": "object", "properties": {
         "resume": {"type": "string"}, "jd": {"type": "string"}},
         "required": ["resume", "jd"]}},
    {"name": "search_questions",
     "description": "Semantic (TF-IDF vector) search over the DSA/Python/AI question bank.",
     "inputSchema": {"type": "object", "properties": {
         "query": {"type": "string"}, "k": {"type": "integer", "default": 5}},
         "required": ["query"]}},
    {"name": "score_answer",
     "description": "Score a candidate's interview answer for a question_id, with feedback.",
     "inputSchema": {"type": "object", "properties": {
         "question_id": {"type": "string"}, "answer": {"type": "string"}},
         "required": ["question_id", "answer"]}},
]


def call_tool(name: str, arguments: dict) -> dict:
    if name == "analyze_skill_gap":
        return _orch.analyze(arguments["resume"], arguments["jd"])
    if name == "search_questions":
        return {"results": _q_index.search(arguments["query"], int(arguments.get("k", 5)))}
    if name == "score_answer":
        return _orch.evaluate(arguments["question_id"], arguments["answer"])
    return {"error": f"unknown tool {name}", "available": [t["name"] for t in TOOLS]}
