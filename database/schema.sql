-- PostgreSQL + pgvector schema (production path; demo runs without a DB)
-- Enable once:  CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS candidates (
    id          BIGSERIAL PRIMARY KEY,
    name        TEXT NOT NULL,
    email       TEXT UNIQUE NOT NULL,
    resume_text TEXT NOT NULL,
    created_at  TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS job_descriptions (
    id         BIGSERIAL PRIMARY KEY,
    title      TEXT NOT NULL,
    company    TEXT,
    jd_text    TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS questions (
    id         TEXT PRIMARY KEY,               -- e.g. 'dsa-1'
    skill      TEXT NOT NULL,
    category   TEXT NOT NULL,
    difficulty TEXT CHECK (difficulty IN ('easy','medium','hard')),
    question   TEXT NOT NULL,
    keywords   TEXT[] NOT NULL DEFAULT '{}',
    embedding  vector(384)                     -- pgvector: semantic search
);
CREATE INDEX IF NOT EXISTS idx_questions_skill ON questions (skill);
-- Approximate nearest-neighbour index for cosine search:
-- CREATE INDEX ON questions USING hnsw (embedding vector_cosine_ops);

CREATE TABLE IF NOT EXISTS analyses (
    id            BIGSERIAL PRIMARY KEY,
    candidate_id  BIGINT REFERENCES candidates(id),
    jd_id         BIGINT REFERENCES job_descriptions(id),
    match_score   INT CHECK (match_score BETWEEN 0 AND 100),
    matched_skills TEXT[] DEFAULT '{}',
    gap_skills     TEXT[] DEFAULT '{}',
    created_at    TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS answer_attempts (
    id           BIGSERIAL PRIMARY KEY,
    candidate_id BIGINT REFERENCES candidates(id),
    question_id  TEXT REFERENCES questions(id),
    answer_text  TEXT NOT NULL,
    score        INT CHECK (score BETWEEN 0 AND 100),
    feedback     TEXT[] DEFAULT '{}',
    created_at   TIMESTAMPTZ DEFAULT now()
);

-- Example: semantic question search with pgvector (cosine distance <=>):
-- SELECT id, question, 1 - (embedding <=> $1::vector) AS similarity
-- FROM questions ORDER BY embedding <=> $1::vector LIMIT 5;

-- Example analytics: weakest skills across attempts
-- SELECT q.skill, ROUND(AVG(a.score),1) AS avg_score, COUNT(*) AS attempts
-- FROM answer_attempts a JOIN questions q ON q.id = a.question_id
-- GROUP BY q.skill ORDER BY avg_score ASC;
