"""Generate explicitly fictional demo documents from the checked-in sample."""

from pathlib import Path
import pymupdf
from docx import Document

root = Path(__file__).resolve().parents[1]
text = (root / "data/sample_resumes/student.txt").read_text(encoding="utf-8")
doc = Document()
for line in text.splitlines():
    doc.add_paragraph(line)
doc.save(root / "data/sample_resumes/student.docx")
with pymupdf.open() as pdf:
    page = pdf.new_page()
    page.insert_textbox(pymupdf.Rect(45, 45, 550, 780), text, fontsize=10)
    pdf.save(root / "data/sample_resumes/student.pdf")
