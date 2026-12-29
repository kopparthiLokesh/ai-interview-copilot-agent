"""Load Claude-Skills-style folders: skills/<name>/SKILL.md (frontmatter + body).

These are prompt-skill definitions executed by the free LLM chain / mock,
not by the paid Claude API. See skills/README.md for honest scope.
"""
from pathlib import Path

SKILLS_DIR = Path(__file__).resolve().parent.parent / "skills"


def _parse(text: str) -> dict:
    meta, body = {}, text
    if text.startswith("---"):
        head, _, body = text[3:].partition("\n---")
        for line in head.strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
    return {**meta, "instructions": body.strip()}


def load_skills() -> list[dict]:
    skills = []
    for path in sorted(SKILLS_DIR.glob("*/SKILL.md")):
        skill = _parse(path.read_text(encoding="utf-8"))
        skill["path"] = f"skills/{path.parent.name}/SKILL.md"
        skills.append(skill)
    return skills
