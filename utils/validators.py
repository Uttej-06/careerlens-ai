from pathlib import Path
from config.settings import MAX_FILE_BYTES, MAX_TEXT_CHARS


class ValidationError(ValueError):
    """An expected, safe-to-display input error."""


def validate_file(name: str, data: bytes) -> str:
    extension = Path(name).suffix.lower()
    if extension not in {".pdf", ".docx", ".txt"}:
        raise ValidationError("Choose a PDF, DOCX, or UTF-8 TXT file.")
    if not data:
        raise ValidationError("This file is empty. Choose a document with selectable text.")
    if len(data) > MAX_FILE_BYTES:
        raise ValidationError("The file exceeds the 5 MB limit.")
    if extension == ".pdf" and not data.startswith(b"%PDF-"):
        raise ValidationError("The file contents do not match a PDF document.")
    if extension == ".docx" and not data.startswith(b"PK"):
        raise ValidationError("The file contents do not match a DOCX document.")
    return extension


def validate_text(text: str, label: str = "Resume") -> str:
    text = text.replace("\x00", "").strip()
    if not text or not any(c.isalnum() for c in text):
        raise ValidationError(f"{label} is empty or unreadable. Enter selectable text.")
    if len(text) > MAX_TEXT_CHARS:
        raise ValidationError(f"{label} exceeds the 100,000 character limit.")
    return text
