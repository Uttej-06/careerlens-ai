from collections import Counter
import re

ACTION = re.compile(
    r"\b(?:built|developed|designed|implemented|analyzed|automated|created|tested|reduced|improved|led|deployed|optimized)\b",
    re.I,
)


def analyze_resume(resume: dict) -> dict:
    text = resume["text"]
    bullets = [line.strip() for line in text.splitlines() if re.match(r"\s*(?:[-*•▪]|\d+[.)])\s+", line)]
    weak = []
    for line in bullets:
        reasons = []
        if not ACTION.search(line):
            reasons.append("Start with a specific action you took.")
        if len(line.split()) < 6:
            reasons.append("Add context: what you built and how.")
        if len(line.split()) > 35:
            reasons.append("Split this into shorter statements.")
        if not re.search(r"\d|\b(?:users|tests|accessible|deployed|validated)\b", line, re.I):
            reasons.append("Add a verifiable outcome where available; never invent metrics.")
        if reasons:
            weak.append({"bullet": line, "suggestions": reasons})
    repeated = [
        line
        for line, count in Counter(re.sub(r"\W+", " ", b).strip().lower() for b in bullets).items()
        if count > 1
    ]
    checks = [
        (
            "Contact information",
            bool(resume["emails"] or resume["phones"]),
            "Add a professional email or phone number.",
        ),
        ("Education", bool(resume["education"]), "Add an Education heading and degree details."),
        ("Technical skills", bool(resume["skills"]), "List relevant technical skills you can explain."),
        (
            "Projects or experience",
            bool(resume["projects"] or resume["experience"]),
            "Describe an academic/personal project or internship. Employment is optional.",
        ),
        (
            "Achievement evidence",
            any(ACTION.search(b) and re.search(r"\d|\btests\b|\bdeployed\b", b, re.I) for b in bullets),
            "Connect an action to a verifiable result; do not fabricate numbers.",
        ),
        (
            "Recognizable structure",
            sum(bool(resume["sections"].get(s)) for s in ("education", "skills", "projects", "experience"))
            >= 3,
            "Use clear headings: Education, Skills, Projects, Experience if applicable.",
        ),
        (
            "Bullet clarity",
            bool(bullets)
            and sum(len(b.split()) > 35 or len(b.split()) < 6 for b in bullets) <= len(bullets) / 2,
            "Use concise bullets with concrete actions.",
        ),
        ("Unique statements", not repeated, "Replace repeated bullets with distinct evidence."),
        (
            "Text readability",
            bool(text.split()) and sum(len(line.split()) > 45 for line in text.splitlines()) == 0,
            "Break long text blocks into shorter paragraphs.",
        ),
    ]
    rows = [
        {"check": name, "passed": passed, "suggestion": "Check satisfied." if passed else suggestion}
        for name, passed, suggestion in checks
    ]
    return {
        "score": round(100 * sum(r["passed"] for r in rows) / len(rows), 1),
        "checks": rows,
        "suggestions": [r["suggestion"] for r in rows if not r["passed"]],
        "weak_bullets": weak,
        "repeated_phrases": repeated,
        "word_count": len(text.split()),
        "experience_note": "Professional employment is optional; project evidence satisfies the experience check.",
        "formatting_note": "Text-only checks cannot inspect columns, typography, or an employer's ATS. This is a heuristic completeness review, not a hiring prediction.",
    }
