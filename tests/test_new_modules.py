"""Tests for skills, DSA, ETL, MCP server, ML/DL. Run from project root:
python3 -m unittest discover -s tests -v   (ML test skips without sklearn)"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend import dsa
from backend.skills_loader import load_skills
from data_engineering.etl import run_etl


class TestSkills(unittest.TestCase):
    def test_three_skills_with_frontmatter(self):
        skills = load_skills()
        self.assertEqual({s["name"] for s in skills},
                         {"interview-skill-gap", "mock-answer-evaluator",
                          "dsa-question-generator"})
        for s in skills:
            self.assertTrue(s["description"])
            self.assertIn("Workflow", s["instructions"])


class TestDSA(unittest.TestCase):
    def test_binary_search(self):
        self.assertEqual(dsa.binary_search([1, 3, 5, 7], 5), 2)
        self.assertEqual(dsa.binary_search([1, 3, 5, 7], 4), -1)
        self.assertEqual(dsa.binary_search([], 1), -1)

    def test_bfs_dfs(self):
        g = {"a": ["b", "c"], "b": ["d"], "c": ["d"], "d": []}
        self.assertEqual(dsa.bfs(g, "a"), ["a", "b", "c", "d"])
        self.assertEqual(dsa.dfs(g, "a"), ["a", "b", "d", "c"])

    def test_top_k_heap(self):
        self.assertEqual(dsa.top_k([5, 1, 9, 3, 9], 3), [9, 9, 5])
        self.assertEqual(dsa.top_k([1], 0), [])

    def test_coin_change_dp(self):
        self.assertEqual(dsa.coin_change([1, 2, 5], 11), 3)
        self.assertEqual(dsa.coin_change([2], 3), -1)

    def test_sliding_window_and_two_sum(self):
        self.assertEqual(dsa.longest_unique_substring("abcabcbb"), 3)
        self.assertEqual(dsa.two_sum([2, 7, 11], 9), (0, 1))
        self.assertIsNone(dsa.two_sum([1, 2], 9))


class TestETL(unittest.TestCase):
    def test_pipeline_cleans_and_aggregates(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = run_etl(db_path=Path(tmp) / "wh.db")
        s = report["stats"]
        self.assertEqual((s["raw"], s["dupes"], s["dropped_missing"],
                          s["clamped"], s["loaded"]), (12, 1, 2, 1, 9))
        self.assertEqual(report["analytics"]["weakest_skill"], "deep learning")
        skills = {r["skill"] for r in
                  report["analytics"]["avg_score_per_skill_weakest_first"]}
        self.assertIn("dsa", skills)  # 'DSA'/'dsa' normalized to one skill


class TestMCPServer(unittest.TestCase):
    def test_stdio_jsonrpc_lifecycle(self):
        msgs = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {
                "name": "search_questions",
                "arguments": {"query": "sliding window", "k": 2}}},
            {"jsonrpc": "2.0", "id": 4, "method": "tools/call",
             "params": {"name": "nope", "arguments": {}}},
        ]
        proc = subprocess.run(
            [sys.executable, str(ROOT / "mcp_server.py")],
            input="\n".join(json.dumps(m) for m in msgs),
            capture_output=True, text=True, timeout=30, cwd=ROOT)
        replies = [json.loads(l) for l in proc.stdout.splitlines() if l.strip()]
        self.assertEqual([r["id"] for r in replies], [1, 2, 3, 4])  # no reply to notification
        self.assertEqual(replies[0]["result"]["serverInfo"]["name"], "interview-copilot")
        self.assertEqual(len(replies[1]["result"]["tools"]), 3)
        payload = json.loads(replies[2]["result"]["content"][0]["text"])
        self.assertTrue(payload["results"])
        self.assertIn("error", replies[3])


class TestMLDL(unittest.TestCase):
    def test_train_evaluate_predict(self):
        try:
            import sklearn  # noqa: F401
        except ImportError:
            self.skipTest("scikit-learn not installed (pip install scikit-learn)")
        from backend.ml_model import predict_answer_quality, train_and_evaluate
        res = train_and_evaluate()
        fitted = res.pop("_fitted")
        self.assertGreaterEqual(res["dataset_rows"], 100)
        for name, m in res["models"].items():
            self.assertGreaterEqual(m["accuracy"], 0.8, name)
            self.assertGreaterEqual(m["f1"], 0.8, name)
        strong = predict_answer_quality(
            "Use a hash map, one pass, complement; example from my project, O(n).", fitted)
        weak = predict_answer_quality("I do not know, maybe a loop somehow.", fitted)
        for name in fitted:
            self.assertGreater(strong[name]["strong_probability"],
                               weak[name]["strong_probability"], name)


if __name__ == "__main__":
    unittest.main()
