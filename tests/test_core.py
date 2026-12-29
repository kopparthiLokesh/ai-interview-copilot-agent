"""Run: python3 -m unittest discover -s tests -v   (stdlib only)"""
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend import llm
from backend.agents import Orchestrator, extract_skills
from backend.llm import build_context, generate
from backend.mcp_tools import TOOLS, call_tool
from backend.rag import TFIDFIndex
from backend.question_bank import SKILL_DOCS

RESUME = "Python SQL machine learning RAG LLM PostgreSQL. Built a project on GitHub."
JD = "Claude prompt engineering MCP agentic ai vector database pgvector DSA Python SQL"


class TestCopilot(unittest.TestCase):
    def setUp(self):
        self.orch = Orchestrator()

    def test_skill_extraction(self):
        self.assertIn("python", extract_skills(RESUME))
        self.assertIn("mcp", extract_skills(JD))

    def test_analyze_gaps_and_score(self):
        r = self.orch.analyze(RESUME, JD)
        a = r["analysis"]
        self.assertIn("python", a["matched_skills"])
        self.assertIn("mcp", a["gap_skills"])
        self.assertTrue(0 <= a["score"] <= 100)
        self.assertTrue(r["questions"])
        self.assertTrue(r["study_plan"])

    def test_rag_retrieval(self):
        hits = TFIDFIndex(SKILL_DOCS).search("pgvector embeddings vector search", k=2)
        self.assertTrue(hits)
        self.assertGreater(hits[0]["score"], 0)

    def test_evaluator_rewards_good_answer(self):
        good = self.orch.evaluate("dsa-1",
            "Hash map dictionary one pass complement example project O(n) complexity " * 3)
        bad = self.orch.evaluate("dsa-1", "I do not know.")
        self.assertGreater(good["score"], bad["score"])
        self.assertTrue(good["feedback"])

    def test_mcp_tools(self):
        self.assertEqual({t["name"] for t in TOOLS},
                         {"analyze_skill_gap", "search_questions", "score_answer"})
        out = call_tool("search_questions", {"query": "sliding window substring", "k": 3})
        self.assertTrue(out["results"])
        self.assertIn("error", call_tool("nope", {}))

    def test_mock_llm_and_context_budget(self):
        with patch.dict(os.environ, {}, clear=True):  # no keys -> mock
            self.assertIn("mock", generate("hi")["provider"])
        ctx = build_context("word " * 500, "jd " * 500, [], token_budget=50)
        self.assertLessEqual(len(ctx.split()), 60)

    def test_free_provider_chain_groq_first_then_fallback(self):
        ok = {"choices": [{"message": {"content": '{"summary": "live"}'}}]}
        env = {"GROQ_API_KEY": "test", "GEMINI_API_KEY": "test"}
        with patch.dict(os.environ, env, clear=True), \
                patch.object(llm, "_post", return_value=ok) as post:
            out = generate("hi")
            self.assertEqual(out["provider"], "groq")  # primary free tier
            self.assertIn("api.groq.com", post.call_args[0][0])
        # Groq throttled -> Gemini; both fail -> mock (never raises)
        calls = {"n": 0}
        def flaky(*a, **k):
            calls["n"] += 1
            if calls["n"] == 1:
                raise RuntimeError("429 rate limited")
            return ok
        with patch.dict(os.environ, env, clear=True), \
                patch.object(llm, "_post", side_effect=flaky):
            self.assertEqual(generate("hi")["provider"], "gemini")
        with patch.dict(os.environ, env, clear=True), \
                patch.object(llm, "_post", side_effect=RuntimeError("down")):
            out = generate("hi")
            self.assertIn("mock", out["provider"])
            self.assertEqual(set(out["errors"]), {"groq", "gemini"})

    def test_openrouter_free_model_and_ollama_opt_in(self):
        ok = {"choices": [{"message": {"content": "{}"}}]}
        with patch.dict(os.environ, {"OPENROUTER_API_KEY": "test"}, clear=True), \
                patch.object(llm, "_post", return_value=ok) as post:
            out = generate("hi")
            self.assertEqual(out["provider"], "openrouter")
            self.assertTrue(post.call_args[0][1]["model"].endswith(":free"))
        # Ollama is NOT tried unless enabled (mock stays instant offline)
        with patch.dict(os.environ, {}, clear=True):
            self.assertIsNone(llm.provider_status()["ollama"])
        with patch.dict(os.environ, {"OLLAMA_ENABLED": "1"}, clear=True), \
                patch.object(llm, "_post", return_value=ok) as post:
            out = generate("hi")
            self.assertEqual(out["provider"], "ollama")
            self.assertIn("localhost:11434", post.call_args[0][0])


if __name__ == "__main__":
    unittest.main()
