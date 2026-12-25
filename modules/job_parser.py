import re
from modules.skill_extractor import extract_skills, canonicalize, taxonomy
from utils.text_processing import degree_levels
from utils.validators import validate_text


def parse_job(
    text: str,
    title: str = "Target role",
    company: str = "",
    level: str = "Internship",
    category: str = "Software Engineering",
) -> dict:
    text = validate_text(text, "Job description")
    required, preferred = set(), set()
    mode = "required"
    for line in text.splitlines():
        if re.search(r"\b(?:preferred|nice.to.have|optional|bonus)\b", line, re.I):
            mode = "preferred"
        elif re.search(r"\b(?:required|requirements|must.have|essential|mandatory)\b", line, re.I):
            mode = "required"
        found = set(extract_skills(line))
        (preferred if mode == "preferred" else required).update(found)
    preferred -= required
    education_lines = [line.strip() for line in text.splitlines() if degree_levels(line)]
    experience = [
        line.strip()
        for line in text.splitlines()
        if re.search(r"\d+\s*(?:[–-]\s*\d+\s*)?\+?\s*years?\b", line, re.I)
    ]
    return {
        "text": text,
        "title": title.strip()[:120] or "Target role",
        "company": company.strip()[:120],
        "level": level,
        "category": category,
        "required": sorted(required),
        "preferred": sorted(preferred),
        "education_requirements": education_lines,
        "degrees": sorted(degree_levels("\n".join(education_lines))),
        "experience_requirements": experience,
        "categories": {
            cat: [s for s in sorted(required | preferred) if taxonomy()[s]["category"] == cat]
            for cat in sorted({v["category"] for v in taxonomy().values()})
        },
    }


def correct_skills(job: dict, required: list[str], preferred: list[str]) -> dict:
    result = dict(job)
    result["required"] = canonicalize(required)
    result["preferred"] = sorted(set(canonicalize(preferred)) - set(result["required"]))
    result["categories"] = {
        cat: [
            s
            for s in sorted(set(result["required"] + result["preferred"]))
            if taxonomy()[s]["category"] == cat
        ]
        for cat in sorted({v["category"] for v in taxonomy().values()})
    }
    return result
