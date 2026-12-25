from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
MAX_FILE_BYTES = 5 * 1024 * 1024
MAX_TEXT_CHARS = 100_000
MAX_PAGES = 30
MAX_DOCX_EXPANDED = 20 * 1024 * 1024
DB_PATH = Path(os.environ.get("CAREERLENS_DB_PATH", str(ROOT / "private" / "history.db")))
WEIGHTS = {"required": 0.40, "preferred": 0.15, "similarity": 0.20, "projects": 0.15, "education": 0.10}
ALGORITHM_VERSION = "1.0.0"
