from contextlib import contextmanager
from pathlib import Path
import sqlite3
from modules.skill_extractor import taxonomy


@contextmanager
def connect(path):
    connection = sqlite3.connect(path, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA secure_delete = ON")
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def initialize(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with connect(path) as db:
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version > 1:
            raise sqlite3.DatabaseError("Unsupported database schema version")
        db.executescript(Path(__file__).with_name("schema.sql").read_text(encoding="utf-8"))
        for skill, info in taxonomy().items():
            db.execute("INSERT OR IGNORE INTO skill_categories(name) VALUES (?)", (info["category"],))
            db.execute(
                "INSERT OR IGNORE INTO skills(name, category_id) SELECT ?, id FROM skill_categories WHERE name = ?",
                (skill, info["category"]),
            )
