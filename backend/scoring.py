"""Explainable, ML-like scoring: weighted features -> logistic (sigmoid) score.

Same shape as a small logistic-regression model, but weights are hand-set so
it runs with zero training data and every score can be explained in interview.
"""
import math


def sigmoid(x: float) -> float:
    return 1 / (1 + math.exp(-x))


def skill_match_score(matched: int, required: int, project_evidence: int) -> dict:
    coverage = matched / required if required else 0.0
    evidence = min(project_evidence / 3, 1.0)
    raw = -2.2 + 3.4 * coverage + 1.1 * evidence
    score = round(sigmoid(raw) * 100)
    return {"score": score, "coverage_pct": round(coverage * 100),
            "features": {"skill_coverage": round(coverage, 3),
                         "project_evidence": round(evidence, 3)},
            "model": "logistic(sigmoid) over coverage + evidence features"}


def answer_score(keyword_hits: int, keyword_total: int, words: int,
                 has_example: bool, has_complexity: bool) -> dict:
    coverage = keyword_hits / keyword_total if keyword_total else 0.0
    length = min(words / 80, 1.0)
    raw = -2.4 + 3.2 * coverage + 0.9 * length + 0.7 * has_example + 0.6 * has_complexity
    return {"score": round(sigmoid(raw) * 100),
            "features": {"keyword_coverage": round(coverage, 3),
                         "answer_length": round(length, 3),
                         "has_example": has_example,
                         "mentions_complexity": has_complexity}}
