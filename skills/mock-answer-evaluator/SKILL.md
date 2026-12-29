---
name: mock-answer-evaluator
description: Score a candidate's mock interview answer 0-100 against expected keywords, structure and example quality, and give one concrete improvement. Use during mock interview practice.
---

# Mock Answer Evaluator

## Workflow
1. List the question's expected keywords/concepts.
2. Mark each covered / missed in the answer (synonyms count).
3. Check structure: direct answer first, explanation, example/project, complexity or trade-off.
4. Score: keyword coverage 60, structure 20, concrete example 20.
5. Give exactly one highest-impact fix plus a 2-sentence model opening.

## Output format (strict JSON)
```json
{"score": 0, "covered": [""], "missed": [""],
 "feedback": "", "model_opening": ""}
```

## Rules
- Be specific: name the missed concept, not "add more detail".
- Reward honest "I have not used X, but here is how I would approach it".
- Penalize buzzword stuffing without explanation.
