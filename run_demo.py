"""Zero-dependency demo: python3 run_demo.py  (no API key, no pip install)."""
import json
from pathlib import Path

from backend.agents import Orchestrator
from backend.llm import build_context, generate
from backend.mcp_tools import TOOLS, call_tool

root = Path(__file__).parent
resume = (root / "sample_data/resume.txt").read_text()
jd = (root / "sample_data/jd.txt").read_text()

result = Orchestrator().analyze(resume, jd)
a = result["analysis"]
print(f"=== AI Interview Copilot Agent (demo mode) ===")
print(f"Match score : {a['score']}/100  (skill coverage {a['coverage_pct']}%)")
print(f"Matched     : {', '.join(a['matched_skills'])}")
print(f"Gaps        : {', '.join(a['gap_skills'])}")
print("\nStudy plan:")
for s in result["study_plan"]:
    print(" -", s)
print("\nInterview questions:")
for q in result["questions"]:
    print(f" [{q['id']}] ({q['category']}) {q['question']}")
print("\nRAG retrieved context:", [r["title"] for r in result["retrieved_context"]])
print("LLM coach:", generate(build_context(resume, jd, result["retrieved_context"])))
print("\nMCP-style tools:", [t["name"] for t in TOOLS])
demo = call_tool("score_answer", {"question_id": "dsa-1", "answer":
    "Use a hash map dictionary, one pass, check complement. Example: my dedup project. O(n) time."})
print("Evaluator demo:", json.dumps(demo, indent=1))
