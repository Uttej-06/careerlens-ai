"""Review tracked release inputs without printing document contents or secrets."""

from pathlib import Path
import re
import subprocess

root = Path(__file__).resolve().parents[1]
files = subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode().split("\0")
files = [name for name in files if name]
for name in files:
    path = Path(name)
    assert path.parts[0] not in {"private", "artifacts", ".venv", "uploads"}, f"Private path tracked: {name}"
    assert "node_modules" not in path.parts and not name.startswith(("web/dist/", "web/public/models/", "web/public/runtime/")), (
        f"Generated dependency/build path tracked: {name}"
    )
    assert path.suffix not in {".db", ".sqlite", ".sqlite3", ".log"}, f"Runtime file tracked: {name}"
    assert name != ".streamlit/secrets.toml" and not path.name.startswith(".env"), (
        f"Secret file tracked: {name}"
    )
    if path.suffix in {".py", ".md", ".json", ".txt", ".yml", ".toml", ".sql", ".js", ".html", ".css"}:
        text = (root / path).read_text(encoding="utf-8-sig")
        assert not re.search(
            r"sk-[A-Za-z0-9]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----", text
        ), f"Potential credential in {name}"
        if path.suffix == ".md":
            for target in re.findall(r"!?\[[^\]]*\]\(([^)]+)\)", text):
                if not target.startswith(("http", "#")):
                    assert (root / path.parent / target.split("#")[0]).exists(), (
                        f"Broken local link in {name}: {target}"
                    )
questions = (root / "docs/VIVA_QA.md").read_text(encoding="utf-8")
assert [int(n) for n in re.findall(r"^(\d+)\.", questions, re.M)] == list(range(1, 101))
print(
    f"Release input check passed: {len(files)} tracked files; local document links valid; 100 viva entries; no forbidden paths or recognized credential patterns."
)
print(
    "This limited pattern scan supplements source review; it is not a proof that arbitrary private data cannot exist."
)
