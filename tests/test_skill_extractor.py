import pytest
from modules.skill_extractor import extract_skills, canonicalize
from utils.validators import ValidationError


def test_aliases_and_boundaries():
    found = extract_skills("JavaScript, C++, C#, Python3, postgres, RESTful APIs; JavaScript again")
    assert set(found) == {"JavaScript", "C++", "C#", "Python", "PostgreSQL", "REST APIs"}
    assert "Java" not in found and "C" not in found and "R" not in found


def test_duplicate_skills():
    assert canonicalize(["python", "Python3", "Python"]) == ["Python"]
    assert len(extract_skills("Python Python\nPython")) == 1


def test_no_substring_false_positives():
    assert not extract_skills("Djangoish JavaBeans cargo github reactivate")


def test_negated_and_learning_mentions():
    assert not extract_skills("No experience with Docker\nLearning Java\nPlan to learn Python")
    assert set(extract_skills("Built Python API with 10 passing tests")) == {"Python"}


def test_unknown_manual_skill():
    with pytest.raises(ValidationError, match="Unknown skill"):
        canonicalize(["made-up framework"])
