"""Multi-agent system: Analyzer -> Question -> Evaluator, run by an Orchestrator.

Each agent has one job, structured (dict/JSON) input-output, and hands off
through shared state — the pattern interviewers ask about for Agentic AI.
"""
import re

from .question_bank import QUESTIONS, SKILL_DOCS
from .rag import TFIDFIndex
from .scoring import answer_score, skill_match_score

# skill -> (category, aliases)
TAXONOMY = {
    "claude": ("Claude & Prompt Engineering", ["claude"]),
    "claude skills": ("Claude & Prompt Engineering", ["claude skills", "claude skill"]),
    "prompt engineering": ("Claude & Prompt Engineering", ["prompt engineering", "prompting", "few-shot"]),
    "llm": ("LLM & Context Engineering", ["llm", "llms", "large language model"]),
    "context engineering": ("LLM & Context Engineering", ["context engineering", "context window"]),
    "rag": ("LLM & Context Engineering", ["rag", "retrieval augmented", "retrieval-augmented"]),
    "agentic ai": ("Agentic AI & MCP", ["agentic", "ai agent", "multi-agent", "multi agent"]),
    "mcp": ("Agentic AI & MCP", ["mcp", "model context protocol"]),
    "machine learning": ("ML & Deep Learning", ["machine learning", "scikit-learn", "sklearn"]),
    "deep learning": ("ML & Deep Learning", ["deep learning", "pytorch", "transformer", "distilbert", "lstm"]),
    "postgresql": ("Databases & Vector DB", ["postgresql", "postgres"]),
    "sql": ("Databases & Vector DB", ["sql"]),
    "vector database": ("Databases & Vector DB", ["vector database", "pgvector", "vector search", "embeddings"]),
    "data engineering": ("Databases & Vector DB", ["data engineering", "etl", "data pipeline"]),
    "dsa": ("DSA & Python", ["dsa", "data structures", "algorithms"]),
    "python": ("DSA & Python", ["python"]),
    "fastapi": ("AI Engineering", ["fastapi"]),
    "power bi": ("Data Analytics", ["power bi"]),
    "excel": ("Data Analytics", ["excel"]),
}


def extract_skills(text: str):
    low = " " + text.lower() + " "
    return {skill for skill, (_, aliases) in TAXONOMY.items()
            if any(re.search(rf"(?<![a-z]){re.escape(a)}(?![a-z])", low) for a in aliases)}


class AnalyzerAgent:
    """Compares resume skills vs JD skills; outputs match score + gaps."""

    def run(self, resume: str, jd: str) -> dict:
        resume_skills, jd_skills = extract_skills(resume), extract_skills(jd)
        matched = sorted(resume_skills & jd_skills)
        gaps = sorted(jd_skills - resume_skills)
        evidence = len(re.findall(r"\b(project|built|developed|github|deployed)\b", resume.lower()))
        by_category = {}
        for s in sorted(jd_skills):
            cat = TAXONOMY[s][0]
            by_category.setdefault(cat, {"required": [], "matched": [], "gap": []})
            by_category[cat]["required"].append(s)
            by_category[cat]["matched" if s in matched else "gap"].append(s)
        return {"matched_skills": matched, "gap_skills": gaps,
                "resume_skills": sorted(resume_skills), "jd_skills": sorted(jd_skills),
                "by_category": by_category,
                **skill_match_score(len(matched), len(jd_skills), evidence)}


class QuestionAgent:
    """Picks interview questions: gap skills first (prep), then matched (depth)."""

    def __init__(self):
        self.index = TFIDFIndex(
            [{"id": q["id"], "text": q["question"] + " " + q["skill"]} for q in QUESTIONS])

    def run(self, analysis: dict, jd: str, n: int = 6) -> list:
        picked, seen = [], set()
        for skill in analysis["gap_skills"] + analysis["matched_skills"]:
            for q in QUESTIONS:
                if q["skill"] == skill and q["id"] not in seen:
                    picked.append({**q, "why": f"covers {'gap' if skill in analysis['gap_skills'] else 'matched'} skill: {skill}"})
                    seen.add(q["id"])
                    break
            if len(picked) >= n:
                return picked
        for hit in self.index.search(jd, k=n):  # RAG fill-in
            q = next((x for x in QUESTIONS if x["id"] == hit["id"]), None)
            if q and q["id"] not in seen:
                picked.append({**q, "why": f"RAG retrieval score {hit['score']}"})
                seen.add(q["id"])
            if len(picked) >= n:
                break
        return picked


class EvaluatorAgent:
    """Scores a candidate answer against expected keywords + structure."""

    def run(self, question_id: str, answer: str) -> dict:
        q = next((x for x in QUESTIONS if x["id"] == question_id), None)
        if q is None:
            return {"error": f"unknown question_id {question_id}"}
        low = answer.lower()
        hits = [k for k in q["keywords"] if k in low]
        missed = [k for k in q["keywords"] if k not in low]
        result = answer_score(len(hits), len(q["keywords"]), len(answer.split()),
                              bool(re.search(r"\b(example|project|built|for instance)\b", low)),
                              bool(re.search(r"o\(|complexity|time|space", low)))
        feedback = []
        if missed:
            feedback.append(f"Add these points: {', '.join(missed)}.")
        if not result["features"]["has_example"]:
            feedback.append("Add a concrete project example (STAR format).")
        if not result["features"]["mentions_complexity"]:
            feedback.append("Mention time/space complexity or measurable impact.")
        if not feedback:
            feedback.append("Strong answer: covers key points with example and impact.")
        return {"question": q["question"], "keywords_hit": hits,
                "keywords_missed": missed, "feedback": feedback, **result}


class Orchestrator:
    """Coordinates agents + RAG retrieval; the 'multi-agent system' entry point."""

    def __init__(self):
        self.analyzer = AnalyzerAgent()
        self.question_agent = QuestionAgent()
        self.evaluator = EvaluatorAgent()
        self.doc_index = TFIDFIndex(SKILL_DOCS)

    def analyze(self, resume: str, jd: str, n_questions: int = 6) -> dict:
        analysis = self.analyzer.run(resume, jd)
        questions = self.question_agent.run(analysis, jd, n_questions)
        retrieved = self.doc_index.search(jd, k=3)
        plan = [f"Learn/practice: {s} ({TAXONOMY[s][0]})" for s in analysis["gap_skills"]] or \
               ["No gaps vs this JD — practice depth questions and mock answers."]
        return {"analysis": analysis, "questions": questions,
                "retrieved_context": retrieved, "study_plan": plan}

    def evaluate(self, question_id: str, answer: str) -> dict:
        return self.evaluator.run(question_id, answer)
