import pymupdf
from modules.matching_engine import match_resume
from modules.resume_analyzer import analyze_resume
from modules.skill_gap_analyzer import analyze_gaps
from modules.roadmap_generator import generate_roadmap
from modules.project_recommender import recommend_projects
from modules.report_generator import generate_report


def test_gap_and_roadmap_grounded(resume, job):
    result = match_resume(resume, job)
    gaps = analyze_gaps(result, job)
    rest = next(g for g in gaps if g["skill"] == "REST APIs")
    assert rest["priority"] == "High" and rest["evidence"] == []
    for days in (7, 30):
        plan = generate_roadmap(gaps, days)
        assert len(plan) == days
        assert plan[0]["skill"] == "REST APIs"
        assert {p["skill"] for p in plan} <= {g["skill"] for g in gaps if g["priority"] != "Maintain"}
    assert generate_roadmap([]) == []


def test_project_recommendations_and_overlap(resume, job):
    gaps = analyze_gaps(match_resume(resume, job), job)
    results = recommend_projects(gaps, "Campus service request API built with Python")
    api = next(p for p in results if p["title"] == "Campus service request API")
    assert "REST APIs" in api["addresses"]
    assert api["mode"] == "Extend an existing related project"
    assert recommend_projects([], "") == []


def test_report_valid_private_and_escaped(resume, job):
    job["title"] = '<script>alert("sample")</script> & backend'
    result = match_resume(resume, job)
    report = generate_report(
        resume,
        job,
        result,
        analyze_resume(resume),
        generate_roadmap(analyze_gaps(result, job), 30),
        "2026-12-20T00:00:00+00:00",
    )
    assert report.startswith(b"%PDF-")
    with pymupdf.open(stream=report, filetype="pdf") as doc:
        text = "\n".join(p.get_text() for p in doc)
        assert len(doc) >= 2
    assert "CareerLens AI" in text and "REST APIs" in text and "Day 30" in text
    assert "2026-12-20" in text
    assert "alex@example.com" not in text and "Alex Example" not in text and "202 555" not in text


def test_student_not_penalized_for_no_employment(resume):
    review = analyze_resume(resume)
    check = next(c for c in review["checks"] if c["check"] == "Projects or experience")
    assert check["passed"]


def test_weak_bullets_and_repetition():
    from modules.resume_parser import parse_resume

    review = analyze_resume(parse_resume("Skills\nPython\nProjects\n- Made app\n- Made app"))
    assert len(review["weak_bullets"]) == 2
    assert review["repeated_phrases"] == ["made app"]
