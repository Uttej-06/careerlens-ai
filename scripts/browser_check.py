"""Real Chromium journey against a running local server; only synthetic data."""

import json
import re
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
screens = ROOT / "assets/screenshots"
screens.mkdir(exist_ok=True, parents=True)
artifacts = ROOT / "artifacts"
artifacts.mkdir(exist_ok=True)
checks = []

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 1100}, device_scale_factor=1)
    page = context.new_page()
    page.goto("http://127.0.0.1:8517", wait_until="networkidle")
    expect(page.get_by_role("heading", name="Your career, with a clearer direction.")).to_be_visible(
        timeout=60000
    )
    page.screenshot(path=str(screens / "dashboard.png"), full_page=True)
    checks.append("Dashboard loads in Chromium")

    def nav(name):
        page.locator('[data-testid="stSidebar"]').get_by_text(name, exact=True).click()
        expect(page.get_by_role("radio", name=name, exact=True)).to_be_checked()
        titles = {
            "Dashboard": "Your career, with a clearer direction.",
            "Resume Analyzer": "Start with your story.",
            "Job Matcher": "Find the evidence behind your fit.",
            "Skill Gap Analysis": "Turn unknowns into next steps.",
            "Learning Roadmap": "Make your next week count.",
            "Job Comparison": "Compare roles on the same evidence.",
            "Analysis History": "Your preparation, over time.",
        }
        expect(page.get_by_role("heading", name=titles[name], exact=True)).to_be_visible()
        expect(page.locator('[data-testid="stApp"]')).to_have_attribute(
            "data-test-script-state", "notRunning"
        )
        expect(page.locator('[data-testid="stException"]')).to_have_count(0)

    nav("Resume Analyzer")
    page.locator('input[type="file"]').set_input_files(str(ROOT / "data/sample_resumes/student.pdf"))
    page.get_by_role("button", name="Extract uploaded document", exact=True).click()
    expect(
        page.get_by_text("Text extracted. Review it below, then analyze the resume.", exact=True)
    ).to_be_visible()
    expect(page.get_by_role("textbox", name="Resume text — review or edit before analysis")).to_have_value(
        re.compile("Alex Example")
    )
    checks.append("Actual PDF upload and extraction")
    page.get_by_role("button", name="Analyze resume", exact=True).click()
    expect(page.get_by_role("heading", name="A stronger resume, section by section")).to_be_visible()
    expect(page.locator('[data-testid="stApp"]')).to_have_attribute("data-test-script-state", "notRunning")
    page.get_by_text("Review extracted information", exact=True).scroll_into_view_if_needed()
    page.screenshot(path=str(screens / "resume-analysis.png"), full_page=True)

    page.locator('input[type="file"]').set_input_files(str(ROOT / "data/sample_resumes/student.docx"))
    page.get_by_role("button", name="Extract uploaded document", exact=True).click()
    expect(page.get_by_role("textbox", name="Resume text — review or edit before analysis")).to_have_value(
        re.compile("Campus Library Dashboard")
    )
    page.get_by_role("button", name="Analyze resume", exact=True).click()
    checks.append("Actual DOCX upload and analysis")

    page.locator('input[type="file"]').set_input_files(str(ROOT / "data/sample_resumes/student.txt"))
    page.get_by_role("button", name="Extract uploaded document", exact=True).click()
    expect(page.get_by_role("textbox", name="Resume text — review or edit before analysis")).to_have_value(
        re.compile("Alex Example")
    )
    page.get_by_role("textbox", name="Resume text — review or edit before analysis").fill(
        (ROOT / "data/sample_resumes/student.txt").read_text(encoding="utf-8")
    )
    page.get_by_role("button", name="Analyze resume", exact=True).click()
    checks.append("TXT upload and editable manual text analysis")

    nav("Job Matcher")
    page.get_by_role("button", name="Extract job requirements", exact=True).click()
    expect(page.get_by_role("heading", name="Review the extracted requirements")).to_be_visible()
    page.get_by_role("button", name="Analyze compatibility", exact=True).click()
    expect(page.get_by_role("heading", name="Your compatibility report")).to_be_visible(timeout=30000)
    expect(page.locator('[data-testid="stApp"]')).to_have_attribute("data-test-script-state", "notRunning")
    page.get_by_role("heading", name="Your compatibility report").scroll_into_view_if_needed()
    page.screenshot(path=str(screens / "job-match.png"), full_page=True)
    checks.append("Job extraction, review, scoring, and evidence display")
    with page.expect_download() as download_info:
        page.get_by_role("button", name="Download PDF report", exact=True).click()
    report_path = artifacts / "browser-report.pdf"
    download_info.value.save_as(report_path)
    with pymupdf.open(report_path) as report:
        text = "\n".join(p.get_text() for p in report)
        assert "REST APIs" in text and "CareerLens AI" in text
        assert "alex@example.com" not in text
    checks.append("Downloaded PDF opens and omits candidate contact details")
    page.get_by_role("button", name="Save summary to history", exact=True).click()
    expect(
        page.get_by_text(
            "Summary saved. Resume text, identity, company, and raw job description were not stored.",
            exact=True,
        )
    ).to_be_visible()
    nav("Skill Gap Analysis")
    expect(page.get_by_role("heading", name="Turn unknowns into next steps.")).to_be_visible()
    page.screenshot(path=str(screens / "skill-gaps.png"), full_page=True)
    nav("Learning Roadmap")
    expect(page.get_by_role("heading", name="Projects with a purpose")).to_be_visible()
    page.get_by_text("30-day plan", exact=True).click()
    checks.append("Gap dashboard, 30-day roadmap, project recommendations")
    nav("Job Comparison")
    page.get_by_role("button", name="Load four synthetic job examples", exact=True).click()
    page.get_by_role("button", name="Compare roles", exact=True).click()
    expect(page.get_by_text("Highest evidence compatibility:", exact=False)).to_be_visible()
    checks.append("Four-job comparison")
    nav("Analysis History")
    summary = page.locator('[data-testid="stExpander"]').filter(has_text="Backend Developer Intern").first
    expect(summary.locator("summary")).to_be_visible()
    summary.locator("summary").click()
    summary.get_by_text("Confirm permanent deletion of this summary", exact=True).click()
    expect(summary.get_by_role("button", name="Delete analysis", exact=True)).to_be_enabled()
    summary.get_by_role("button", name="Delete analysis", exact=True).click()
    expect(page.get_by_text("No saved analyses for this history key.", exact=False)).to_be_visible()
    checks.append("Saved summary retrieval and deletion in browser")
    nav("Dashboard")
    mobile_context = browser.new_context(viewport={"width": 390, "height": 844})
    mobile = mobile_context.new_page()
    mobile.goto("http://127.0.0.1:8517", wait_until="networkidle")
    expect(mobile.get_by_role("heading", name="Your career, with a clearer direction.")).to_be_visible()
    expect(mobile.locator('[data-testid="stApp"]')).to_have_attribute("data-test-script-state", "notRunning")
    mobile.evaluate("document.fonts.ready")
    mobile.wait_for_function(
        "[...document.querySelectorAll('main h1, main .hero, main [data-testid=stMetric]')].every(e => e.getBoundingClientRect().right <= window.innerWidth + 2)"
    )
    mobile.screenshot(path=str(screens / "mobile-dashboard.png"), full_page=True, animations="disabled")
    assert mobile.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 2")
    checks.append("Fresh 390px mobile session has readable dashboard and no horizontal page overflow")
    mobile_context.close()
    expect(page.locator('[data-testid="stException"]')).to_have_count(0)
    context.close()
    browser.close()

(artifacts / "browser-check.json").write_text(json.dumps({"passed": checks}, indent=2), encoding="utf-8")
print(json.dumps({"passed": checks}, indent=2))
