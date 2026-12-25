import pytest
from config.settings import ROOT
from modules.resume_parser import parse_resume
from modules.job_parser import parse_job


@pytest.fixture
def resume_text():
    return (ROOT / "data/sample_resumes/student.txt").read_text(encoding="utf-8")


@pytest.fixture
def resume(resume_text):
    return parse_resume(resume_text)


@pytest.fixture
def job():
    return parse_job((ROOT / "data/sample_jobs/backend.txt").read_text(), "Backend Developer Intern")
