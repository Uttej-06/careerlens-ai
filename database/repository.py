from datetime import datetime, timezone
import hashlib
import math
import re
import uuid
from database.db import connect, initialize
from utils.validators import ValidationError


def owner_hash(key: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_-]{32,100}", key):
        raise ValidationError("Use the complete generated history recovery key (32–100 URL-safe characters).")
    return hashlib.sha256(key.encode()).hexdigest()


class HistoryRepository:
    def __init__(self, path):
        self.path = path
        initialize(path)

    def save(self, key: str, job: dict, result: dict) -> str:
        owner = owner_hash(key)
        score = result["score"]
        if score is not None and (not math.isfinite(score) or not 0 <= score <= 100):
            raise ValidationError("Invalid compatibility score.")
        if not 1 <= len(job["title"]) <= 120:
            raise ValidationError("Job title must contain 1–120 characters.")
        identifier, job_id = str(uuid.uuid4()), str(uuid.uuid4())
        with connect(self.path) as db:
            db.execute(
                "INSERT INTO job_descriptions VALUES (?, ?, ?, ?)",
                (job_id, job["title"], job["level"], job["category"]),
            )
            db.execute(
                "INSERT INTO analysis_history VALUES (?, ?, ?, ?, ?, ?)",
                (
                    identifier,
                    owner,
                    job_id,
                    datetime.now(timezone.utc).isoformat(),
                    score,
                    result["algorithm_version"],
                ),
            )
            for component, value in result["components"].items():
                db.execute(
                    "INSERT INTO analysis_results VALUES (?, ?, ?, ?)",
                    (identifier, component, value, result["effective_weights"][component]),
                )
            for requirement in ("required", "preferred"):
                for skill in sorted(set(job[requirement])):
                    status = (
                        "demonstrated"
                        if skill in result["demonstrated"]
                        else "mentioned"
                        if skill in result["evidence"]
                        else "missing"
                    )
                    skill_row = db.execute("SELECT id FROM skills WHERE name = ?", (skill,)).fetchone()
                    if skill_row is None:
                        raise ValidationError("History contains a skill outside the catalog.")
                    db.execute(
                        "INSERT INTO extracted_skills VALUES (?, ?, ?, ?)",
                        (identifier, skill_row["id"], requirement, status),
                    )
        return identifier

    def list(self, key: str) -> list[dict]:
        with connect(self.path) as db:
            rows = db.execute(
                "SELECT a.id, a.created_at, a.score, a.algorithm_version, j.title, j.level, j.category FROM analysis_history a JOIN job_descriptions j ON a.job_id = j.id WHERE a.owner_hash = ? ORDER BY a.created_at DESC",
                (owner_hash(key),),
            ).fetchall()
            results = []
            for row in rows:
                item = dict(row)
                item["skills"] = [
                    dict(s)
                    for s in db.execute(
                        "SELECT s.name, e.requirement, e.status FROM extracted_skills e JOIN skills s ON s.id = e.skill_id WHERE e.analysis_id = ?",
                        (row["id"],),
                    ).fetchall()
                ]
                item["components"] = [
                    dict(c)
                    for c in db.execute(
                        "SELECT component, value, weight FROM analysis_results WHERE analysis_id = ?",
                        (row["id"],),
                    ).fetchall()
                ]
                results.append(item)
            return results

    def delete(self, key: str, identifier: str) -> bool:
        with connect(self.path) as db:
            row = db.execute(
                "SELECT job_id FROM analysis_history WHERE id = ? AND owner_hash = ?",
                (identifier, owner_hash(key)),
            ).fetchone()
            if row is None:
                return False
            db.execute(
                "DELETE FROM analysis_history WHERE id = ? AND owner_hash = ?", (identifier, owner_hash(key))
            )
            db.execute("DELETE FROM job_descriptions WHERE id = ?", (row["job_id"],))
            return True
