---
name: dsa-question-generator
description: Generate DSA/Python interview questions matched to a candidate's gap skills and difficulty, with expected keywords and complexity targets. Use when building a practice set.
---

# DSA Question Generator

## Workflow
1. Read the gap skills and target difficulty (easy/medium).
2. Pick patterns first (hash map, sliding window, two pointers, BFS/DFS,
   binary search, heap top-k, DP), then one question per pattern.
3. For each question give: statement, input/output example, expected
   keywords, target time/space complexity, one follow-up twist.

## Output format (strict JSON)
```json
{"questions": [{"pattern": "", "question": "", "example": "",
  "keywords": [""], "complexity": "O(n) time, O(n) space", "follow_up": ""}]}
```

## Rules
- Python-first solutions; mention the data structure before the code.
- No trick questions; every question must be solvable in 25 minutes.
- Reference implementations live in `backend/dsa.py` in this repo.
