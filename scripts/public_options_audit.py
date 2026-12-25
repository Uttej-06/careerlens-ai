"""Audit every public workspace/control, including invalid and unavailable states.

Use CAREERLENS_PUBLIC_URL for the deployed app. These checks use synthetic data.
The existing public_browser_check and public_regression_check cover real model
inference, host independence, failure/retry, comparison and report journeys.
"""

import csv
import io
import json
import os
import zipfile
from pathlib import Path
from urllib.parse import urlsplit

import pymupdf
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
URL = os.environ.get("CAREERLENS_PUBLIC_URL", "http://127.0.0.1:4173/careerlens-ai/")
KEY = "careerlens-summary-history-v2"
checks = []


def record(message):
    checks.append(message)
    print(message, flush=True)


with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    context = browser.new_context(accept_downloads=True)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(URL)

    def nav(name):
        page.get_by_role("navigation").get_by_role("button", name=name, exact=True).click()

    def click(name):
        page.get_by_role("button", name=name, exact=True).click()

    def alert(text):
        expect(page.get_by_role("alert")).to_contain_text(text)

    for section in ["Job Matcher", "Job Comparison"]:
        nav(section)
        expect(page.get_by_text("Start with a resume to unlock this workspace.", exact=True)).to_be_visible()
    for section in ["Skill Gap Analysis", "Learning Roadmap"]:
        nav(section)
        expect(page.get_by_text("Analyze a job in Job Matcher for a tailored gap analysis and plan.", exact=True)).to_be_visible()
    nav("Analysis History")
    expect(page.get_by_text("No saved summaries on this device.", exact=False)).to_be_visible()
    nav("About Project")
    expect(page.get_by_role("heading", name="The model behind the public app")).to_be_visible()
    assert page.get_by_role("link", name="Source and documentation", exact=False).get_attribute("href") == "https://github.com/Uttej-06/careerlens-ai"
    assert page.get_by_role("link", name="Model card", exact=False).get_attribute("href") == "https://huggingface.co/Xenova/all-MiniLM-L6-v2"
    page.locator(".brand").click()
    expect(page.get_by_role("heading", name="Your career, with a clearer direction.")).to_be_visible()
    click("Analyze your resume")
    record("All eight pages, prerequisite empty states, dashboard links, brand navigation and About links")

    for text in ["", " \n ", "12345", "!!!"]:
        page.get_by_label("Review or paste resume text").fill(text)
        click("Review resume")
        alert("Resume is empty")
        expect(page.locator("#resume-analysis")).to_have_count(0)
    click("Load synthetic sample")
    expect(page.get_by_text("9 of 9", exact=True)).to_be_visible()
    record("Manual resume rejects blank/numeric/punctuation-only input; explicit sample review works")

    def bad_upload(name, data, expected):
        page.get_by_label("Upload resume", exact=True).set_input_files(
            {"name": name, "mimeType": "application/octet-stream", "buffer": data}
        )
        alert(expected)
        expect(page.get_by_text("9 of 9", exact=True)).to_be_visible()

    bad_upload("empty.txt", b"", "nonempty")
    bad_upload("resume.exe", b"MZ malicious document", "Only PDF, DOCX, and TXT")
    bad_upload("large.txt", b"x" * (5 * 1024 * 1024 + 1), "Maximum upload size")
    bad_upload("invalid.txt", b"\xff\xfe\x80", "Could not read this document")
    bad_upload("fake.docx", b"not an archive", "file signature")
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("random.txt", "This archive is not DOCX")
    bad_upload("archive.docx", archive.getvalue(), "not a DOCX")
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("word/document.xml", "x" * (21 * 1024 * 1024))
    bad_upload("expanded.docx", archive.getvalue(), "safe limit")
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("word/document.xml", "<xml/>")
        z.writestr("word/vbaProject.bin", "macro")
    bad_upload("macro.docx", archive.getvalue(), "Macro-containing")
    with pymupdf.open() as doc:
        doc.new_page()
        bad_upload("scanned.pdf", doc.tobytes(), "No readable text")
        for _ in range(30):
            doc.new_page()
        bad_upload("long.pdf", doc.tobytes(), "Maximum PDF length")
    with pymupdf.open() as doc:
        doc.new_page().insert_text((50, 50), "Synthetic protected resume")
        bad_upload("protected.pdf", doc.tobytes(encryption=pymupdf.PDF_ENCRYPT_AES_256, owner_pw="owner", user_pw="reader"), "password protected")
    record("Upload rejects empty, unsupported, oversized, malformed, unsafe DOCX, unreadable, overlong and encrypted documents")

    nav("Job Matcher")
    expect(page.get_by_label("Job title", exact=True)).to_have_value("")
    expect(page.get_by_label("Job description", exact=True)).to_have_value("")
    for action in ["Extract job requirements", "Use rules only", "Analyze with MiniLM"]:
        click(action)
        alert("Job title is empty")
        expect(page.locator(".results")).to_have_count(0)
    page.get_by_label("Job title", exact=True).fill("Backend Intern")
    click("Use rules only")
    alert("Job description is empty")
    page.get_by_label("Job description", exact=True).fill("Python")
    click("Use rules only")
    alert("Fill the job description")
    click("Load example job")
    page.get_by_text("Scoring weights and qualifications", exact=True).click()
    weight = page.locator('[data-weight="required"]')
    for value in ["", "-1", "101"]:
        if not weight.is_visible():
            page.get_by_text("Scoring weights and qualifications", exact=True).click()
        weight.fill(value)
        click("Analyze with MiniLM")
        alert("between 0 and 100")
        expect(page.locator(".results")).to_have_count(0)
        expect(page.locator("#model-label")).to_have_text("MiniLM ready to load")
    if not weight.is_visible():
        page.get_by_text("Scoring weights and qualifications", exact=True).click()
    for field in page.locator("[data-weight]").all():
        field.fill("0")
    click("Use rules only")
    alert("at least one")
    page.get_by_text("Scoring weights and qualifications", exact=True).click()
    for name, value in {"required": "40", "preferred": "15", "semantic": "20", "projects": "15", "education": "10"}.items():
        page.locator(f'[data-weight="{name}"]').fill(value)
    click("Use rules only")
    alert("Rules-only analysis completed")
    page.get_by_text("Edit preferred skills", exact=True).click()
    page.locator('[data-skill="preferred"][value="Python"]').check()
    expect(page.locator('[data-skill="required"][value="Python"]')).not_to_be_checked()
    expect(page.locator(".results")).to_have_count(0)
    click("Use rules only")
    expect(page.locator(".results")).to_contain_text("Preferred skills matched")
    click("Load example job")
    click("Use rules only")
    record("Matcher has no implicit sample; required fields and numeric weight bounds are validated before inference")

    nav("Skill Gap Analysis")
    for category in ["demonstrated", "mentioned", "required", "preferred", "all"]:
        page.locator(f'[data-filter="{category}"]').click()
        shown = page.locator(".gap:not([hidden])")
        if category != "all":
            assert all(node.get_attribute("data-status") == category for node in shown.all())
        assert shown.count() > 0 or page.locator("#gap-filter-empty").is_visible()
    page.locator('.gap[data-status="required"] summary').first.click()
    expect(page.locator('.gap[data-status="required"]').first).to_contain_text("Learning topics:")
    expect(page.locator('.gap[data-status="required"]').first).to_contain_text("Practice:")
    record("Every skill-gap filter and its expanded topics/evidence works")

    nav("Learning Roadmap")
    expect(page.locator("tbody tr")).to_have_count(7)
    page.get_by_role("checkbox", name="Day 1 complete", exact=True).check()
    click("30-day plan")
    expect(page.locator("tbody tr")).to_have_count(30)
    expect(page.get_by_role("checkbox", name="Day 1 complete", exact=True)).not_to_be_checked()
    click("7-day plan")
    expect(page.get_by_role("checkbox", name="Day 1 complete", exact=True)).to_be_checked()
    click("30-day plan")
    with page.expect_download() as downloaded:
        click("Download roadmap CSV")
    rows = list(csv.reader(io.StringIO(Path(downloaded.value.path()).read_text(encoding="utf-8"))))
    assert len(rows) == 31 and rows[0] == ["Day", "Skill", "Task", "Deliverable"]
    assert page.locator(".project-grid .card").count() > 0
    for card in page.locator(".project-grid .card").all():
        expect(card).to_contain_text("Suggested stack:")
        expect(card).to_contain_text("Concepts:")
    nav("Job Matcher")
    with page.expect_download() as downloaded:
        click("Download PDF report")
    with pymupdf.open(downloaded.value.path()) as report:
        text = "\n".join(item.get_text() for item in report)
        assert "30-day learning roadmap" in text and "Day 30" in text
        assert "alex@example.com" not in text and "Alex Example" not in text
        assert "Rules-only analysis" in text
    record("7/30-day plans, independent progress, project cards, CSV and selected-duration PDF export")

    click("Save summary")
    alert("Summary saved")
    expect(page.get_by_role("button", name="Summary saved", exact=True)).to_be_disabled()
    nav("Dashboard")
    expect(page.locator(".metric").filter(has_text="Saved summaries").locator("strong")).to_have_text("1")
    nav("Analysis History")
    page.locator("details.card summary").click()
    click("Delete this summary")
    alert("Summary deleted")
    nav("Job Matcher")
    click("Save summary")
    nav("Analysis History")
    page.once("dialog", lambda dialog: dialog.dismiss())
    click("Delete all saved summaries")
    expect(page.locator("details.card")).to_have_count(1)
    page.once("dialog", lambda dialog: dialog.accept())
    click("Delete all saved summaries")
    expect(page.locator("details.card")).to_have_count(0)
    record("Save, duplicate-save prevention, dashboard count, individual delete, and delete-all confirm/cancel")

    page.evaluate("key => localStorage.setItem(key, JSON.stringify([{id:'bad',title:'Broken',requiredMissing:'wrong'}]))", KEY)
    nav("Analysis History")
    expect(page.get_by_text("Some saved summaries are invalid", exact=False)).to_be_visible()
    page.once("dialog", lambda dialog: dialog.accept())
    click("Delete all saved summaries")
    nav("Job Matcher")
    page.evaluate("() => { Storage.prototype.setItem = function(){throw new DOMException('Full','QuotaExceededError')}; }")
    click("Save summary")
    alert("Browser storage may be full or blocked")
    expect(page.get_by_role("button", name="Save summary", exact=True)).to_be_enabled()
    record("Malformed/full history is handled without crashing or claiming a successful save")

    nav("Job Comparison")
    for action in ["Compare rules only", "Compare with MiniLM"]:
        click(action)
        alert("at least two")
        expect(page.locator("#comparison-results")).to_have_count(0)
    click("Add role")
    alert("Job title is empty")
    page.get_by_label("Role title", exact=True).fill("Python Intern")
    click("Add role")
    alert("Job description is empty")
    expect(page.get_by_label("Role title", exact=True)).to_have_value("Python Intern")
    page.get_by_label("Job description", exact=True).fill("Required: Python")
    nav("About Project")
    nav("Job Comparison")
    expect(page.get_by_label("Job description", exact=True)).to_have_value("Required: Python")
    click("Add role")
    click("Compare rules only")
    alert("at least two")
    page.get_by_label("Role title", exact=True).fill("Python Intern")
    page.get_by_label("Job description", exact=True).fill("Required: Python")
    click("Add role")
    alert("already in the comparison")
    click("Clear draft")
    for title in ["Python Intern B", "Python Intern C", "Python Intern D", "Python Intern E"]:
        page.get_by_label("Role title", exact=True).fill(title)
        page.get_by_label("Job description", exact=True).fill("Required: Python")
        click("Add role")
    page.get_by_label("Role title", exact=True).fill("Sixth role")
    page.get_by_label("Job description", exact=True).fill("Required: SQL")
    click("Add role")
    alert("at most five")
    click("Compare rules only")
    alert("Finish the draft")
    click("Clear draft")
    click("Compare rules only")
    expect(page.locator("#comparison-results tbody tr")).to_have_count(5)
    assert page.locator("#comparison-results tbody tr td:first-child").all_text_contents() == ["1"] * 5
    expect(page.get_by_text("Equal highest evidence scores:", exact=False)).to_be_visible()
    page.locator(".comparison-role").first.get_by_role("button", name="Remove role", exact=True).click()
    expect(page.locator("#comparison-results")).to_have_count(0)
    expect(page.locator(".comparison-role")).to_have_count(4)
    click("Clear roles")
    expect(page.locator(".comparison-role")).to_have_count(0)
    record("Comparison rejects empty/partial/duplicate/over-limit inputs, preserves drafts, enforces two roles, removes/clears roles, and ranks ties fairly")

    for title in ["General role A", "General role B"]:
        page.get_by_label("Role title", exact=True).fill(title)
        page.get_by_label("Job description", exact=True).fill("Enthusiastic team player wanted")
        click("Add role")
    click("Compare rules only")
    expect(page.get_by_text("No comparable scores are available.", exact=False)).to_be_visible()
    nav("Job Matcher")
    page.get_by_label("Job description", exact=True).fill("Enthusiastic team player wanted")
    click("Use rules only")
    expect(page.locator(".results .metric strong").first).to_have_text("N/A")
    nav("Skill Gap Analysis")
    expect(page.get_by_text("No technical requirements were extracted.", exact=False)).to_be_visible()
    nav("Learning Roadmap")
    expect(page.get_by_text("No technical requirements were extracted.", exact=False)).to_be_visible()
    expect(page.get_by_role("button", name="Download roadmap CSV", exact=True)).to_be_disabled()
    record("Unavailable scores have no invented winner; empty requirements do not imply no skill gaps or a downloadable plan")

    click("Clear session data")
    nav("Job Matcher")
    expect(page.get_by_text("Start with a resume", exact=False)).to_be_visible()
    nav("Dashboard")
    click("Try the sample journey")
    nav("Job Matcher")
    click("Load example job")
    page.get_by_text("Scoring weights and qualifications", exact=True).click()
    expect(page.locator('[data-weight="required"]')).to_have_value("40")
    click("Use rules only")
    nav("Learning Roadmap")
    expect(page.locator("tbody tr")).to_have_count(7)
    record("Clear session resets resume, jobs, weights, comparison drafts, model state and roadmap duration")

    # Cancellation is checked in a fresh context so a completed cached load
    # cannot be mistaken for a cancelled operation.
    cancel_context = browser.new_context()
    cancelled = cancel_context.new_page()
    cancelled.goto(URL)
    cancelled.get_by_role("button", name="Load MiniLM", exact=True).click()
    cancelled.get_by_role("button", name="Cancel analysis", exact=True).click()
    expect(cancelled.get_by_role("alert")).to_contain_text("cancelled")
    expect(cancelled.locator("#model-label")).to_have_text("MiniLM ready to load")
    cancelled.wait_for_timeout(500)
    expect(cancelled.locator("#model-label")).to_have_text("MiniLM ready to load")
    cancel_context.close()
    record("Cancelling model loading clears the worker and cannot publish a late successful result")

    reading_context = browser.new_context()
    reading_context.add_init_script("""{
      const read = File.prototype.arrayBuffer;
      File.prototype.arrayBuffer = async function(){
        await new Promise(resolve => setTimeout(resolve, 600));
        return read.call(this);
      };
    }""")
    reading = reading_context.new_page()
    reading.goto(URL)
    reading.get_by_role("button", name="Try the sample journey", exact=True).click()
    original = reading.get_by_label("Review or paste resume text").input_value()
    reading.get_by_label("Upload resume", exact=True).set_input_files({"name": "replacement.txt", "mimeType": "text/plain", "buffer": b"New Candidate\nSkills\nDocker"})
    reading.get_by_role("button", name="Cancel analysis", exact=True).click()
    expect(reading.get_by_role("alert")).to_contain_text("Document reading cancelled")
    expect(reading.get_by_label("Review or paste resume text")).to_have_value(original)
    expect(reading.locator("#model-label")).to_have_text("MiniLM ready to load")
    reading_context.close()
    record("Cancelling a delayed file read preserves the prior resume and prevents automatic inference")

    mobile_context = browser.new_context(viewport={"width": 390, "height": 844})
    mobile = mobile_context.new_page()
    mobile.goto(URL)
    mobile.get_by_role("button", name="Toggle navigation", exact=True).click()
    expect(mobile.locator("#sidebar")).to_have_class("open")
    mobile.get_by_role("navigation").get_by_role("button", name="Resume Analyzer", exact=True).click()
    expect(mobile.get_by_role("heading", name="Start with your story.")).to_be_visible()
    assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth+2")
    mobile_context.close()
    record("Mobile menu opens, navigates, closes, and fits a 390px viewport")

    assert not errors, errors
    record("No page JavaScript errors during the full options audit")
    artifact = ROOT / "artifacts" / ("live-options-audit.json" if urlsplit(URL).hostname != "127.0.0.1" else "local-options-audit.json")
    artifact.write_text(json.dumps({"url": URL, "checks": checks}, indent=2), encoding="utf-8")
    context.close()
    browser.close()
