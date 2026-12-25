import secrets
import sqlite3
import pytest
from database.repository import HistoryRepository, owner_hash
from database.db import connect
from modules.matching_engine import match_resume
from utils.validators import ValidationError


def test_insert_retrieve_isolate_delete(tmp_path, resume, job):
    path = tmp_path / "test.db"
    repo = HistoryRepository(path)
    key, other = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
    result = match_resume(resume, job)
    identifier = repo.save(key, job, result)
    assert repo.list(key)[0]["id"] == identifier
    assert repo.list(key)[0]["score"] == result["score"]
    assert repo.list(other) == []
    assert not repo.delete(other, identifier)
    assert HistoryRepository(path).list(key)[0]["id"] == identifier
    assert repo.delete(key, identifier)
    assert repo.list(key) == []
    with connect(path) as db:
        for table in ("analysis_history", "job_descriptions", "analysis_results", "extracted_skills"):
            assert db.execute(f"SELECT count(*) FROM {table}").fetchone()[0] == 0
    raw = path.read_bytes()
    assert b"alex@example.com" not in raw and b"Alex Example" not in raw and key.encode() not in raw


def test_parameterized_title(tmp_path, resume, job):
    repo = HistoryRepository(tmp_path / "test.db")
    job["title"] = "'); DROP TABLE analysis_history; --"
    key = secrets.token_urlsafe(32)
    repo.save(key, job, match_resume(resume, job))
    assert repo.list(key)[0]["title"] == job["title"]


def test_transaction_rollback(tmp_path, resume, job):
    repo = HistoryRepository(tmp_path / "test.db")
    result = match_resume(resume, job)
    job["required"].append("Nonexistent")
    key = secrets.token_urlsafe(32)
    with pytest.raises(ValidationError):
        repo.save(key, job, result)
    assert repo.list(key) == []
    with connect(repo.path) as db:
        assert db.execute("SELECT count(*) FROM job_descriptions").fetchone()[0] == 0


def test_key_validation():
    with pytest.raises(ValidationError):
        owner_hash("short")


def test_foreign_keys_enforced(tmp_path):
    repo = HistoryRepository(tmp_path / "test.db")
    with pytest.raises(sqlite3.IntegrityError), connect(repo.path) as db:
        db.execute("INSERT INTO analysis_results VALUES ('missing', 'required', 1, 1)")
