"""Real-browser public edition checks, including actual pretrained-model inference."""

import json
import os
import time
from pathlib import Path
from urllib.parse import urlsplit
import pymupdf
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
URL = os.environ.get("CAREERLENS_PUBLIC_URL", "http://127.0.0.1:4173/careerlens-ai/")
TAG = "live" if urlsplit(URL).hostname != "127.0.0.1" else "public-local"
ARTIFACTS = ROOT / "artifacts"
SCREENSHOTS = ROOT / "assets/screenshots"
ARTIFACTS.mkdir(exist_ok=True)
checks = []


def record(message):
    checks.append(message)
    print(message, flush=True)


with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 1080})
    page = context.new_page()
    errors, posts, hosts = [], [], set()
    model_requests, model_failures = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("requestfailed", lambda request: print(
        f"Failed browser request: {request.url}: {request.failure}", flush=True
    ))
    page.on("response", lambda response: print(
        f"HTTP {response.status}: {response.url}", flush=True
    ) if response.status >= 400 else None)
    page.on("console", lambda message: print(
        f"Browser {message.type}: {message.text}", flush=True
    ) if message.type in {"error", "warning"} else None)
    context.on("request", lambda request: model_requests.append(request.url)
               if request.url.endswith("/onnx/model_quantized.onnx") else None)
    context.on("requestfailed", lambda request: model_failures.append(request.failure)
               if "/models/" in request.url or "/runtime/" in request.url else None)
    page.on(
        "request",
        lambda request: (
            hosts.add(urlsplit(request.url).hostname),
            posts.append(request.method) if request.method not in {"GET", "HEAD"} else None,
        ),
    )
    page.goto(URL, wait_until="networkidle")
    expect(page.get_by_role("heading", name="Your career, with a clearer direction.")).to_be_visible()
    page.screenshot(path=str(SCREENSHOTS / f"{TAG}-dashboard.png"), full_page=True)
    record("Public dashboard rendered")

    def nav(name):
        page.get_by_role("navigation").get_by_role("button", name=name, exact=True).click()

    nav("Resume Analyzer")
    for filename in ["student.pdf", "student.docx", "student.txt"]:
        page.get_by_label("Upload resume", exact=True).set_input_files(
            str(ROOT / "data/sample_resumes" / filename)
        )
        expect(page.locator("#uploaded-file")).to_contain_text(filename, timeout=30000)
        expect(page.get_by_label("Review or paste resume text")).to_have_value(
            __import__("re").compile("Alex Example")
        )
        page.wait_for_function("""() => {
            const alert = document.querySelector('[role="alert"]');
            return alert?.textContent.includes('Model-based section retrieval completed')
                || alert?.classList.contains('error');
        }""", timeout=245000)
        expect(page.get_by_role("alert")).to_contain_text("Model-based section retrieval completed")
        expect(page.get_by_text("9 of 9", exact=True)).to_be_visible()
        expect(page.get_by_role("heading", name="Your next improvements")).to_be_visible()
        expect(page.locator(".evidence")).to_have_count(6)
        record(f"Parsed and reviewed {filename}")
    assert len(model_requests) == 1, f"Expected one cold model download, got {len(model_requests)}"
    assert not model_failures, f"Failed model downloads: {model_failures}"
    record("Cold model load makes one ONNX request with no failed model/runtime downloads")
    page.screenshot(path=str(SCREENSHOTS / f"{TAG}-resume.png"), full_page=True)

    nav("Job Matcher")
    page.get_by_role("button", name="Load example job", exact=True).click()
    page.get_by_role("button", name="Analyze with MiniLM", exact=True).click()
    start = time.monotonic()
    try:
        expect(page.get_by_role("alert")).to_contain_text("Real model inference completed", timeout=245000)
    except Exception:
        page.screenshot(path=str(ARTIFACTS / f"{TAG}-model-error.png"), full_page=True)
        print("Visible alert:", page.get_by_role("alert").all_text_contents(), flush=True)
        print("Page errors:", errors, flush=True)
        raise
    expect(page.get_by_text("MiniLM inference complete", exact=True)).to_be_visible()
    expect(page.get_by_role("heading", name="What the model actually matched")).to_be_visible()
    expect(page.locator("#model-label")).to_have_text("MiniLM loaded")
    result = page.locator(".results .metric strong").all_text_contents()
    evidence = page.locator(".evidence summary").all_text_contents()
    assert len(evidence) > 0 and all("cosine" in item for item in evidence)
    record(
        f"Real MiniLM inference completed in {time.monotonic() - start:.1f}s; metrics: {result}; {len(evidence)} model evidence rows"
    )
    page.get_by_role("heading", name="Your compatibility report").scroll_into_view_if_needed()
    page.screenshot(path=str(SCREENSHOTS / f"{TAG}-model-match.png"), full_page=True)
    with page.expect_download() as downloaded:
        page.get_by_role("button", name="Download PDF report", exact=True).click()
    report_path = ARTIFACTS / f"{TAG}-report.pdf"
    downloaded.value.save_as(report_path)
    with pymupdf.open(report_path) as report:
        report_text = "\n".join(p.get_text() for p in report)
        assert "MiniLM" in report_text and "REST APIs" in report_text
        assert "alex@example.com" not in report_text and "Alex Example" not in report_text
    record("Actual PDF report downloaded, opened, and checked for omitted candidate contacts")
    page.get_by_role("button", name="Save summary", exact=True).click()
    expect(page.get_by_role("alert")).to_contain_text("Summary saved")
    saved = page.evaluate("JSON.parse(localStorage.getItem('careerlens-summary-history-v2'))")
    assert len(saved) == 1 and saved[0]["modelUsed"] is True
    assert "alex@example.com" not in json.dumps(saved)

    nav("Skill Gap Analysis")
    expect(page.get_by_role("heading", name="Turn unknowns into next steps.")).to_be_visible()
    page.screenshot(path=str(SCREENSHOTS / f"{TAG}-gaps.png"), full_page=True)
    nav("Learning Roadmap")
    page.get_by_role("button", name="30-day plan", exact=True).click()
    expect(page.locator("tbody tr")).to_have_count(30)
    expect(page.get_by_role("heading", name="Projects with a purpose")).to_be_visible()
    record("Gap dashboard, 30-day roadmap, and project options")

    nav("Job Comparison")
    page.get_by_role("button", name="Load four synthetic jobs", exact=True).click()
    page.get_by_role("button", name="Compare with MiniLM", exact=True).click()
    expect(page.get_by_role("alert")).to_contain_text("Comparison completed", timeout=245000)
    expect(page.locator("tbody tr")).to_have_count(4)
    assert all("MiniLM" in row for row in page.locator("tbody tr").all_text_contents())
    record("Four-job comparison completed with actual model inference")

    nav("Resume Analyzer")
    page.get_by_role("button", name="Analyze all sections with MiniLM", exact=True).click()
    expect(page.get_by_role("alert")).to_contain_text(
        "Model-based section retrieval completed", timeout=245000
    )
    expect(page.locator(".evidence")).to_have_count(6)
    record("Six-question model retrieval across resume sections")

    nav("Analysis History")
    page.locator("details.card summary").click()
    page.get_by_role("button", name="Delete this summary", exact=True).click()
    expect(page.get_by_text("No saved summaries on this device.", exact=False)).to_be_visible()
    assert page.evaluate("JSON.parse(localStorage.getItem('careerlens-summary-history-v2'))") == []
    record("Opt-in summary saved and deleted")

    mobile_context = browser.new_context(viewport={"width": 390, "height": 844})
    mobile = mobile_context.new_page()
    mobile.goto(URL, wait_until="networkidle")
    expect(mobile.get_by_role("heading", name="Your career, with a clearer direction.")).to_be_visible()
    mobile.evaluate("document.fonts.ready")
    assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth+2")
    mobile.screenshot(path=str(SCREENSHOTS / f"{TAG}-mobile.png"), full_page=True)
    record("Mobile dashboard checked at 390px")
    assert not posts, "Unexpected outbound non-GET requests"
    assert not errors, f"Browser JavaScript errors: {errors}"
    record("No outbound POST/PUT requests and no page JavaScript errors")
    (ARTIFACTS / f"{TAG}-browser-check.json").write_text(
        json.dumps(
            {
                "url": URL,
                "checks": checks,
                "model_metrics": result,
                "model_evidence": evidence,
                "network_hosts": sorted(str(h) for h in hosts),
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    mobile_context.close()
    context.close()
    browser.close()
