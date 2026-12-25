import copy
import pytest
from modules.matching_engine import match_resume, compare_jobs, technical_similarity
from modules.job_parser import parse_job, correct_skills
from modules.resume_parser import parse_resume
from utils.scoring import weighted_score
from utils.validators import ValidationError
from config.settings import WEIGHTS


def test_exact_weighted_example():
    components = {"required": 0.75, "preferred": 0.5, "similarity": 0.6, "projects": 0.5, "education": 1.0}
    score, effective = weighted_score(components, WEIGHTS)
    assert score == 67.0
    assert effective == WEIGHTS


def test_missing_data_renormalized():
    components = {"required": 1.0, "preferred": None, "similarity": 0.5, "projects": 0.0, "education": None}
    score, effective = weighted_score(components, WEIGHTS)
    assert score == 66.7
    assert effective["preferred"] == 0 and effective["education"] == 0
    assert sum(effective.values()) == pytest.approx(1)


def test_all_missing_not_zero():
    score, weights = weighted_score(dict.fromkeys(WEIGHTS), WEIGHTS)
    assert score is None and not any(weights.values())


@pytest.mark.parametrize(
    "weights",
    [dict.fromkeys(WEIGHTS, 0), {**WEIGHTS, "required": -1}, {**WEIGHTS, "required": float("nan")}, {}],
)
def test_bad_weights(weights):
    with pytest.raises(ValidationError):
        weighted_score(dict.fromkeys(WEIGHTS, 0.5), weights)


def test_expected_missing_skills(resume, job):
    result = match_resume(resume, job)
    assert result["required_missing"] == ["REST APIs"]
    assert result["preferred_missing"] == ["Docker", "PostgreSQL"]
    assert result["components"]["required"] == 0.8
    assert "Python" in result["demonstrated"]
    assert "Testing" in result["partial"]
    assert 0 < result["score"] < 100


def test_protected_attributes_do_not_change_matching(resume_text, job):
    original = match_resume(parse_resume(resume_text), job)
    changed = (
        resume_text.replace("Alex Example", "Different Person")
        .replace("8.4/10", "5.0/10")
        .replace("Example Institute of Technology", "Another College")
    )
    changed += "\nPersonal\nGender: female\nAge: 51\nReligion: none\nNationality: example\n"
    after = match_resume(parse_resume(changed), job)
    assert original["components"] == after["components"]
    assert original["score"] == after["score"]


def test_skill_repetition_does_not_increase_score(resume, job):
    changed = copy.deepcopy(resume)
    changed["text"] += "\nPython " * 1000
    assert match_resume(changed, job)["score"] == match_resume(resume, job)["score"]


def test_name_and_institution_matching_catalog_do_not_score(resume_text, job):
    changed = resume_text.replace("Alex Example", "Java Python").replace(
        "Example Institute of Technology", "Docker University"
    )
    assert (
        match_resume(parse_resume(changed), job)["score"]
        == match_resume(parse_resume(resume_text), job)["score"]
    )


def test_similarity_identity_disjoint_and_missing():
    assert technical_similarity({"C++", "SQL"}, {"SQL", "C++"}) == pytest.approx(1)
    assert technical_similarity({"Python"}, {"Java"}) == 0
    assert technical_similarity(set(), {"Java"}) == 0
    assert technical_similarity({"Python"}, set()) is None


def test_empty_job_rejected():
    with pytest.raises(ValidationError, match="Job description"):
        parse_job(" ")


def test_job_preferred_modes_and_corrections():
    job = parse_job("Required:\nPython, SQL\nPreferred:\nDocker, SQL\nRequired:\nGit\n2+ years experience")
    assert job["required"] == ["Git", "Python", "SQL"]
    assert job["preferred"] == ["Docker"]
    assert job["experience_requirements"] == ["2+ years experience"]
    corrected = correct_skills(job, ["python"], ["Python", "postgres"])
    assert corrected["required"] == ["Python"] and corrected["preferred"] == ["PostgreSQL"]


def test_no_target_skills_no_fake_percentage(resume):
    result = match_resume(resume, parse_job("Enthusiastic team player wanted"))
    assert result["score"] is None
    assert result["limited"]


def test_multiple_job_comparison(resume):
    jobs = [parse_job("Required: Java, Docker", "Low"), parse_job("Required: Python, SQL, Git", "High")]
    rows = compare_jobs(resume, jobs)
    assert rows[0]["job"]["title"] == "High"
    assert rows[0]["result"]["score"] > rows[1]["result"]["score"]
    assert rows[1]["priority"] == 2


def test_degree_alternatives(resume):
    assert (
        match_resume(resume, parse_job("Bachelor's or master's degree. Required: Python"))["components"][
            "education"
        ]
        == 1
    )
    assert (
        match_resume(resume, parse_job("Master's degree. Required: Python"))["components"]["education"] == 0
    )
