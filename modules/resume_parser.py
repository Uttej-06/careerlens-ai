from io import BytesIO
import re
from zipfile import ZipFile, BadZipFile
import pymupdf
from docx import Document
from config.settings import MAX_PAGES, MAX_DOCX_EXPANDED, MAX_TEXT_CHARS
from modules.skill_extractor import extract_skills
from utils.text_processing import sections, degree_levels
from utils.validators import ValidationError, validate_file, validate_text


def extract_text(name: str, data: bytes) -> str:
    extension = validate_file(name, data)
    try:
        if extension == ".pdf":
            with pymupdf.open(stream=data, filetype="pdf") as document:
                if document.needs_pass:
                    raise ValidationError("This PDF is password protected. Upload an unlocked copy.")
                if len(document) > MAX_PAGES:
                    raise ValidationError("Use a resume with at most 30 pages.")
                parts = []
                for page in document:
                    parts.append(page.get_text(sort=True))
                    if sum(map(len, parts)) > MAX_TEXT_CHARS:
                        raise ValidationError("Extracted text exceeds the 100,000 character limit.")
                text = "\n".join(parts)
        elif extension == ".docx":
            with ZipFile(BytesIO(data)) as archive:
                if (
                    len(archive.infolist()) > 1000
                    or sum(i.file_size for i in archive.infolist()) > MAX_DOCX_EXPANDED
                ):
                    raise ValidationError("This DOCX expands beyond the safe document limit.")
                if "word/document.xml" not in archive.namelist():
                    raise ValidationError("This archive is not a valid Word document.")
                if any("vbaProject" in name for name in archive.namelist()):
                    raise ValidationError("Macro-containing documents are not supported.")
            doc = Document(BytesIO(data))
            # iter_inner_content preserves paragraph/table order.
            parts = []
            for block in doc.iter_inner_content():
                if hasattr(block, "rows"):
                    parts.extend(" | ".join(cell.text for cell in row.cells) for row in block.rows)
                else:
                    parts.append(block.text)
            text = "\n".join(parts)
        else:
            text = data.decode("utf-8-sig")
            if any(ord(c) < 32 and c not in "\n\r\t" for c in text):
                raise ValidationError("TXT must contain plain UTF-8 text, not binary data.")
        if not text.strip():
            raise ValidationError(
                "No readable text found. Scanned PDFs need OCR first; paste the text instead."
            )
        return validate_text(text)
    except ValidationError:
        raise
    except (Exception, BadZipFile) as exc:
        raise ValidationError(
            "The document could not be read. Re-export it as PDF, DOCX, or UTF-8 TXT."
        ) from exc


def parse_resume(text: str) -> dict:
    text = validate_text(text)
    blocks = sections(text)
    header = blocks.get("header", "")
    first = next((line.strip() for line in header.splitlines() if line.strip()), "")
    candidate = (
        first
        if re.fullmatch(r"[^\W\d_]+(?:[ .'-]+[^\W\d_]+){1,4}", first)
        and first.lower() not in {"curriculum vitae", "software engineer"}
        else None
    )
    emails = re.findall(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", text)
    phones = [
        m.group().strip()
        for m in re.finditer(r"(?<!\w)(?:\+?\d[\d ()-]{8,}\d)(?!\w)", header)
        if 10 <= len(re.sub(r"\D", "", m.group())) <= 15
    ]
    education = blocks.get("education", "")
    grades = re.findall(
        r"(?:CGPA|GPA|percentage)\s*[:=-]?\s*\d+(?:\.\d+)?(?:\s*/\s*\d+)?|\b\d{2}(?:\.\d+)?\s*%",
        education,
        re.I,
    )
    colleges = [
        line
        for line in education.splitlines()
        if re.search(r"\b(?:university|college|institute)\b", line, re.I)
    ]
    # Recognized sections keep candidate/contact headers out of technical scoring.
    technical_blocks = [
        blocks[key] for key in ("skills", "projects", "experience", "certifications") if key in blocks
    ]
    technical_text = (
        "\n".join(technical_blocks)
        if technical_blocks
        else "\n".join(
            line
            for line in text.splitlines()
            if line.strip() != candidate
            and not re.search(r"@|\b(?:gender|religion|caste|age|nationality|phone|address)\s*:", line, re.I)
        )
    )
    return {
        "text": text,
        "candidate_name": candidate,
        "emails": list(dict.fromkeys(emails)),
        "phones": list(dict.fromkeys(phones)),
        "sections": blocks,
        "education": education,
        "colleges": colleges,
        "degrees": sorted(degree_levels(education)),
        "grades": grades,
        "skills": extract_skills(technical_text),
        "projects": blocks.get("projects", ""),
        "experience": blocks.get("experience", ""),
        "certifications": blocks.get("certifications", ""),
    }
