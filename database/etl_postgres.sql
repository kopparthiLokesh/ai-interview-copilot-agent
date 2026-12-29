-- PostgreSQL version of the ETL warehouse (data_engineering/etl.py loads
-- the same shape into SQLite locally so it runs free with zero installs).
CREATE TABLE IF NOT EXISTS dim_skill (
  skill_id SERIAL PRIMARY KEY,
  skill    TEXT UNIQUE NOT NULL
);
CREATE TABLE IF NOT EXISTS fact_attempt (
  attempt_id   INTEGER PRIMARY KEY,
  candidate    TEXT NOT NULL,
  question_id  TEXT NOT NULL,
  skill_id     INTEGER NOT NULL REFERENCES dim_skill(skill_id),
  score        INTEGER NOT NULL CHECK (score BETWEEN 0 AND 100),
  attempted_at DATE NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_fact_skill ON fact_attempt(skill_id);
CREATE INDEX IF NOT EXISTS idx_fact_day   ON fact_attempt(attempted_at);

-- Analytics: weakest skills first (drives the study plan)
SELECT d.skill, COUNT(*) AS attempts, ROUND(AVG(f.score), 1) AS avg_score
FROM fact_attempt f JOIN dim_skill d USING (skill_id)
GROUP BY d.skill ORDER BY AVG(f.score);
