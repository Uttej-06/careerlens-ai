import re

SECTION_ALIASES = {
    "education": ["education", "academic qualifications", "academic background"],
    "skills": ["skills", "technical skills", "technologies", "technical expertise"],
    "projects": ["projects", "academic projects", "personal projects", "selected projects"],
    "experience": ["experience", "work experience", "professional experience", "internships", "internship"],
    "certifications": ["certifications", "certificates", "courses"],
    "achievements": ["achievements", "awards", "accomplishments"],
    "summary": ["summary", "profile", "objective", "professional summary"],
}


def sections(text: str) -> dict[str, str]:
    output: dict[str, list[str]] = {"header": []}
    current = "header"
    lookup = {alias: key for key, aliases in SECTION_ALIASES.items() for alias in aliases}
    for line in text.splitlines():
        clean = line.strip().strip("# :–—-").lower()
        heading, sep, rest = clean.partition(":")
        candidate = heading if sep else clean
        if candidate in lookup:
            current = lookup[candidate]
            output.setdefault(current, [])
            if sep and rest.strip():
                output[current].append(line.split(":", 1)[1].strip())
        else:
            output.setdefault(current, []).append(line.strip())
    return {key: "\n".join(lines).strip() for key, lines in output.items()}


def degree_levels(text: str) -> set[str]:
    patterns = {
        "bachelor": r"\b(?:b\.?\s?tech|b\.?\s?e\.?|b\.?sc|bca|bachelor(?:'s)?)\b",
        "master": r"\b(?:m\.?\s?tech|m\.?\s?e\.?|m\.?sc|mca|master(?:'s)?)\b",
        "doctorate": r"\b(?:ph\.?d|doctorate)\b",
        "diploma": r"\bdiploma\b",
    }
    return {level for level, pattern in patterns.items() if re.search(pattern, text, re.I)}
