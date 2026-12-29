"""Data-engineering ETL: raw CSV -> clean -> SQLite warehouse -> analytics.

Pipeline stages (each logged in the run report):
  Extract   read sample_data/attempts_raw.csv (messy on purpose)
  Transform trim/lowercase, dedupe by attempt_id, drop rows with missing
            candidate/score, clamp scores to 0-100, validate dates
  Load      star-ish schema: dim_skill + fact_attempt (SQLite file);
            same DDL for PostgreSQL in database/etl_postgres.sql
  Analytics SQL aggregates: avg score per skill, attempts per day, weakest skill

Run:  python3 -m data_engineering.etl
Stdlib only — no installs. Warehouse file: data_engineering/warehouse.db
"""
import csv
import json
import sqlite3
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "sample_data" / "attempts_raw.csv"
DB = Path(__file__).resolve().parent / "warehouse.db"

SCHEMA = """
DROP TABLE IF EXISTS fact_attempt;
DROP TABLE IF EXISTS dim_skill;
CREATE TABLE dim_skill (skill_id INTEGER PRIMARY KEY, skill TEXT UNIQUE NOT NULL);
CREATE TABLE fact_attempt (
  attempt_id INTEGER PRIMARY KEY,
  candidate TEXT NOT NULL,
  question_id TEXT NOT NULL,
  skill_id INTEGER NOT NULL REFERENCES dim_skill(skill_id),
  score INTEGER NOT NULL CHECK (score BETWEEN 0 AND 100),
  attempted_at TEXT NOT NULL);
"""


def transform(rows: list[dict]) -> tuple[list[dict], dict]:
    clean, seen, stats = [], set(), {"raw": len(rows), "dupes": 0,
                                     "dropped_missing": 0, "clamped": 0}
    for r in rows:
        aid = (r.get("attempt_id") or "").strip()
        if aid in seen:
            stats["dupes"] += 1
            continue
        seen.add(aid)
        candidate = (r.get("candidate") or "").strip()
        score_raw = (r.get("score") or "").strip()
        if not candidate or not score_raw:
            stats["dropped_missing"] += 1
            continue
        score = int(float(score_raw))
        if not 0 <= score <= 100:
            score = max(0, min(100, score))
            stats["clamped"] += 1
        day = date.fromisoformat((r["attempted_at"] or "").strip()).isoformat()
        clean.append({"attempt_id": int(aid), "candidate": candidate,
                      "question_id": r["question_id"].strip(),
                      "skill": r["skill"].strip().lower(),
                      "score": score, "attempted_at": day})
    stats["loaded"] = len(clean)
    return clean, stats


def load(clean: list[dict], db_path: Path = DB) -> sqlite3.Connection:
    con = sqlite3.connect(db_path)
    con.executescript(SCHEMA)
    skills = sorted({r["skill"] for r in clean})
    con.executemany("INSERT INTO dim_skill(skill) VALUES (?)", [(s,) for s in skills])
    skill_id = {s: i + 1 for i, s in enumerate(skills)}
    con.executemany(
        "INSERT INTO fact_attempt VALUES (?,?,?,?,?,?)",
        [(r["attempt_id"], r["candidate"], r["question_id"],
          skill_id[r["skill"]], r["score"], r["attempted_at"]) for r in clean])
    con.commit()
    return con


def analytics(con: sqlite3.Connection) -> dict:
    per_skill = con.execute("""
        SELECT d.skill, COUNT(*), ROUND(AVG(f.score),1)
        FROM fact_attempt f JOIN dim_skill d USING (skill_id)
        GROUP BY d.skill ORDER BY AVG(f.score)""").fetchall()
    per_day = con.execute("""
        SELECT attempted_at, COUNT(*), ROUND(AVG(score),1)
        FROM fact_attempt GROUP BY attempted_at ORDER BY attempted_at""").fetchall()
    return {"avg_score_per_skill_weakest_first":
                [{"skill": s, "attempts": n, "avg_score": a} for s, n, a in per_skill],
            "attempts_per_day":
                [{"day": d, "attempts": n, "avg_score": a} for d, n, a in per_day],
            "weakest_skill": per_skill[0][0] if per_skill else None}


def run_etl(raw_path: Path = RAW, db_path: Path = DB) -> dict:
    with raw_path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    clean, stats = transform(rows)
    con = load(clean, db_path)
    report = {"pipeline": "csv -> clean -> sqlite warehouse -> analytics",
              "stats": stats, "analytics": analytics(con)}
    con.close()
    return report


if __name__ == "__main__":
    print(json.dumps(run_etl(), indent=2))
