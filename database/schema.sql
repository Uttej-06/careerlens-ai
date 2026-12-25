PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS job_descriptions (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL CHECK(length(title) BETWEEN 1 AND 120),
    level TEXT NOT NULL,
    category TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS analysis_history (
    id TEXT PRIMARY KEY,
    owner_hash TEXT NOT NULL,
    job_id TEXT NOT NULL UNIQUE REFERENCES job_descriptions(id),
    created_at TEXT NOT NULL,
    score REAL CHECK(score IS NULL OR (score >= 0 AND score <= 100)),
    algorithm_version TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_history_owner_time ON analysis_history(owner_hash, created_at);
CREATE TABLE IF NOT EXISTS skill_categories (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS skills (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    category_id INTEGER NOT NULL REFERENCES skill_categories(id)
);
CREATE TABLE IF NOT EXISTS extracted_skills (
    analysis_id TEXT NOT NULL REFERENCES analysis_history(id) ON DELETE CASCADE,
    skill_id INTEGER NOT NULL REFERENCES skills(id),
    requirement TEXT NOT NULL CHECK(requirement IN ('required','preferred')),
    status TEXT NOT NULL CHECK(status IN ('demonstrated','mentioned','missing')),
    PRIMARY KEY (analysis_id, skill_id)
);
CREATE TABLE IF NOT EXISTS analysis_results (
    analysis_id TEXT NOT NULL REFERENCES analysis_history(id) ON DELETE CASCADE,
    component TEXT NOT NULL,
    value REAL CHECK(value IS NULL OR (value >= 0 AND value <= 1)),
    weight REAL NOT NULL CHECK(weight >= 0 AND weight <= 1),
    PRIMARY KEY (analysis_id, component)
);
PRAGMA user_version = 1;
