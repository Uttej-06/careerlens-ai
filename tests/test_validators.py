import pytest
from config.settings import MAX_FILE_BYTES, MAX_TEXT_CHARS
from utils.validators import validate_file, validate_text, ValidationError


@pytest.mark.parametrize(
    "name,data",
    [
        ("file.exe", b"code"),
        ("file.pdf", b"not pdf"),
        ("file.docx", b"not zip"),
        ("file.txt", b""),
        ("file.txt", b"a" * (MAX_FILE_BYTES + 1)),
    ],
)
def test_reject_invalid_uploads(name, data):
    with pytest.raises(ValidationError):
        validate_file(name, data)


@pytest.mark.parametrize("text", ["", " \n ", "---", "x" * (MAX_TEXT_CHARS + 1)])
def test_reject_empty_or_oversized_text(text):
    with pytest.raises(ValidationError):
        validate_text(text)


def test_extension_case():
    assert validate_file("safe.TXT", b"Python") == ".txt"
