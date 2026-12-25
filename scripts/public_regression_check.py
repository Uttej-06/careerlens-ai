"""Chrome regression checks for uploaded-file state, stale edits, and model recovery.

Run against a production preview or CAREERLENS_PUBLIC_URL. Inference is real;
only the explicit failure test blocks downloads, then retries normally.
"""

import json
import os
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
URL = os.environ.get("CAREERLENS_PUBLIC_URL", "http://127.0.0.1:4173/careerlens-ai/")
checks = []


def record(message):
    checks.append(message)
    print(message, flush=True)


with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    context = browser.new_context()
    blocked = []
    context.route("**/*", lambda route: (
        (blocked.append(route.request.url), route.abort())
        if any(host in (urlsplit(route.request.url).hostname or "").lower()
               for host in ["huggingface.co", "jsdelivr.net"])
        else route.continue_()
    ))
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(URL)
    expect(page.locator("#model-label")).to_have_text("MiniLM ready to load")
    page.get_by_role("button", name="Load MiniLM", exact=True).click()
    expect(page.get_by_role("alert")).to_contain_text("MiniLM loaded successfully", timeout=245000)
    assert not blocked, "Model still depends on an external model/CDN download"
    record("Real MiniLM loaded with Hugging Face and jsDelivr blocked")

    def nav(name):
        page.get_by_role("navigation").get_by_role("button", name=name, exact=True).click()

    nav("Resume Analyzer")
    page.get_by_label("Upload resume", exact=True).set_input_files(str(ROOT / "data/sample_resumes/student.docx"))
    expect(page.get_by_role("alert")).to_contain_text("Model-based section retrieval completed", timeout=245000)
    expect(page.locator("#uploaded-file")).to_contain_text("student.docx")
    expect(page.get_by_role("heading", name="Your next improvements")).to_be_visible()
    expect(page.locator(".evidence")).to_have_count(6)
    nav("Dashboard")
    nav("Resume Analyzer")
    expect(page.locator("#uploaded-file")).to_contain_text("student.docx")
    record("Upload automatically reviewed; filename, text, and six model results persist across navigation")

    page.get_by_label("Upload resume", exact=True).set_input_files(
        {"name": "broken.pdf", "mimeType": "application/pdf", "buffer": b"not a pdf"}
    )
    expect(page.get_by_role("alert")).to_contain_text("Could not read this document")
    expect(page.locator("#uploaded-file")).to_contain_text("student.docx")
    record("Malformed replacement upload reports failure and preserves the last valid resume")

    page.get_by_label("Review or paste resume text").fill(
        "Taylor Example\nSkills\nSQL\nProjects\n- Built SQL reports with documented joins and tests."
    )
    expect(page.locator("#resume-analysis")).to_be_hidden()
    nav("Job Matcher")  # Applies the current edited resume, without a hidden extra review step.
    page.get_by_label("Job title", exact=True).fill("SQL Intern")
    page.get_by_label("Job description", exact=True).fill("Required skills: SQL")
    page.get_by_role("button", name="Use rules only", exact=True).click()
    expect(page.get_by_role("alert")).to_contain_text("Rules-only analysis completed")
    expect(page.locator(".results .metric strong").nth(1)).to_have_text("100%")
    page.get_by_label("Job description", exact=True).fill("Required skills: JavaScript")
    expect(page.locator(".results")).to_have_count(0)
    page.get_by_role("button", name="Use rules only", exact=True).click()
    expect(page.locator(".results .metric strong").nth(1)).to_have_text("0%")
    expect(page.locator(".results .chip.missing")).to_contain_text("JavaScript")
    record("Edited resume and job text invalidate old results; direct matching uses the current inputs")

    page.get_by_text("Edit required skills", exact=True).click()
    page.locator('[data-skill="required"][value="Docker"]').check()
    expect(page.locator(".results")).to_have_count(0)
    page.get_by_role("button", name="Use rules only", exact=True).click()
    expect(page.locator(".results .metric strong").nth(3)).to_have_text("2")
    record("Checkbox skill correction clears the old score and changes the next match")
    page.get_by_role("button", name="Clear session data", exact=True).click()
    expect(page.locator("#model-label")).to_have_text("MiniLM ready to load")
    record("Clearing session also resets the model-loaded indicator")

    # Cold context: simulate a unavailable model asset, then remove the block.
    failed = browser.new_context()
    failure_page = failed.new_page()
    failed.route("**/models/**", lambda route: route.abort())
    failure_page.goto(URL)
    failure_page.get_by_role("button", name="Load MiniLM", exact=True).click()
    expect(failure_page.locator("#model-label")).to_have_text("MiniLM needs retry", timeout=60000)
    expect(failure_page.get_by_role("alert")).to_contain_text("MiniLM could not load")
    failed.unroute("**/models/**")
    failure_page.get_by_role("button", name="Retry model loading", exact=True).click()
    expect(failure_page.get_by_role("alert")).to_contain_text("MiniLM loaded successfully", timeout=245000)
    record("Blocked download produces an honest error; retry loads the real model successfully")
    assert not errors, errors
    record("No page JavaScript errors in the successful user flow")
    artifact = ROOT / "artifacts" / ("live-regressions.json" if urlsplit(URL).hostname != "127.0.0.1" else "local-regressions.json")
    artifact.write_text(json.dumps({"url": URL, "checks": checks}, indent=2), encoding="utf-8")
    failed.close()
    context.close()
    browser.close()
