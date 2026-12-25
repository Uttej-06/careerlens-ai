from io import BytesIO
from zipfile import ZipFile, ZIP_DEFLATED
import pymupdf
import pytest
from docx import Document
from modules.resume_parser import extract_text, parse_resume
from config.settings import MAX_DOCX_EXPANDED
from utils.validators import ValidationError


def test_pdf_multiple_pages():
    with pymupdf.open() as doc:
        doc.new_page().insert_text((50, 50), "Skills: Python")
        doc.new_page().insert_text((50, 50), "Projects: Built SQL analytics")
        text = extract_text("resume.PDF", doc.tobytes())
    assert "Python" in text and "SQL analytics" in text


def test_docx_tables_and_paragraphs():
    doc = Document()
    doc.add_paragraph("Education")
    doc.add_paragraph("B.Tech Computer Science")
    table = doc.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "Skills"
    table.cell(0, 1).text = "Python SQL"
    doc.add_paragraph("Projects")
    output = BytesIO()
    doc.save(output)
    text = extract_text("resume.docx", output.getvalue())
    assert text.index("Education") < text.index("Python SQL") < text.index("Projects")


@pytest.mark.parametrize(
    "name,data",
    [
        ("x.pdf", b"%PDF-broken"),
        ("x.docx", b"PKbroken"),
        ("x.txt", b"\xff\xfe"),
        ("x.txt", b"binary\x01text"),
    ],
)
def test_malformed_documents(name, data):
    with pytest.raises(ValidationError):
        extract_text(name, data)


def test_scanned_or_empty_pdf():
    with pymupdf.open() as doc:
        doc.new_page()
        with pytest.raises(ValidationError, match="OCR"):
            extract_text("scan.pdf", doc.tobytes())


def test_pdf_page_limit():
    with pymupdf.open() as doc:
        for _ in range(31):
            doc.new_page()
        with pytest.raises(ValidationError, match="30 pages"):
            extract_text("long.pdf", doc.tobytes())


def test_encrypted_pdf():
    with pymupdf.open() as doc:
        doc.new_page().insert_text((50, 50), "Private sample")
        data = doc.tobytes(encryption=pymupdf.PDF_ENCRYPT_AES_256, owner_pw="owner", user_pw="test")
    with pytest.raises(ValidationError, match="password"):
        extract_text("locked.pdf", data)


def test_zip_bomb_guard():
    output = BytesIO()
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr("word/document.xml", b"a" * (MAX_DOCX_EXPANDED + 1))
    with pytest.raises(ValidationError, match="safe document limit"):
        extract_text("bomb.docx", output.getvalue())


def test_plain_text_and_details(resume_text):
    parsed = parse_resume(extract_text("resume.txt", resume_text.encode()))
    assert parsed["candidate_name"] == "Alex Example"
    assert parsed["emails"] == ["alex@example.com"]
    assert parsed["degrees"] == ["bachelor"]
    assert parsed["grades"] == ["CGPA: 8.4/10"]
    assert "Campus Library" in parsed["projects"]
    assert parsed["experience"] == ""


def test_missing_information_not_invented():
    result = parse_resume("Skills\nPython")
    assert result["candidate_name"] is None
    assert not result["emails"] and not result["degrees"] and not result["experience"]


def test_inline_headings():
    result = parse_resume(
        "Education: B.Tech\nSkills: Python\nProjects: Built Python API with validated input handling"
    )
    assert result["degrees"] == ["bachelor"]
    assert "Built Python" in result["projects"]
