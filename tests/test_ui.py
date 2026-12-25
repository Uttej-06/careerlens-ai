from streamlit.testing.v1 import AppTest
from config.settings import ROOT


def button(app, label):
    return next(item for item in app.button if item.label == label)


def test_app_journey(tmp_path, monkeypatch):
    import ui.pages

    monkeypatch.setattr(ui.pages, "DB_PATH", tmp_path / "ui.db")
    app = AppTest.from_file(ROOT / "app.py", default_timeout=30).run()
    assert not app.exception
    assert "Your career" in app.title[0].value
    app.radio(key="navigation").set_value("Resume Analyzer").run()
    button(app, "Load synthetic sample resume").click().run()
    button(app, "Analyze resume").click().run()
    assert not app.exception
    assert app.session_state["resume"]["candidate_name"] == "Alex Example"
    app.radio(key="navigation").set_value("Job Matcher").run()
    button(app, "Extract job requirements").click().run()
    button(app, "Analyze compatibility").click().run()
    assert not app.exception
    assert app.session_state["result"]["required_missing"] == ["REST APIs"]
    button(app, "Save summary to history").click().run()
    assert "saved_id" in app.session_state
    # A fresh visitor is isolated, but the original recovery capability restores access.
    recovered = AppTest.from_file(ROOT / "app.py", default_timeout=30).run()
    recovered.radio(key="navigation").set_value("Analysis History").run()
    assert "No saved analyses" in recovered.info[0].value
    next(
        item for item in recovered.text_input if item.label == "Restore with a saved recovery key"
    ).set_value(app.session_state["history_key"])
    button(recovered, "Restore history").click().run()
    assert not recovered.exception
    assert any("Backend Developer Intern" in item.label for item in recovered.expander)
    for page in ["Skill Gap Analysis", "Learning Roadmap", "Analysis History", "About Project", "Dashboard"]:
        app.radio(key="navigation").set_value(page).run()
        assert not app.exception, page
    app.radio(key="navigation").set_value("Job Comparison").run()
    button(app, "Load four synthetic job examples").click().run()
    button(app, "Compare roles").click().run()
    assert not app.exception
    assert len(app.session_state["comparison_results"]) == 4
    app.radio(key="navigation").set_value("Analysis History").run()
    app.checkbox[0].check().run()
    button(app, "Delete analysis").click().run()
    assert not app.exception
    assert "No saved analyses" in app.info[0].value
    button(app, "Clear resume from this session").click().run()
    assert not app.exception
    assert "resume" not in app.session_state


def test_ui_empty_resume_error():
    app = AppTest.from_file(ROOT / "app.py", default_timeout=30).run()
    app.radio(key="navigation").set_value("Resume Analyzer").run()
    button(app, "Analyze resume").click().run()
    assert not app.exception
    assert "empty" in app.error[0].value.lower()
