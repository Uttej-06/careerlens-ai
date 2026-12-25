from datetime import datetime, timezone
import secrets
import sqlite3
import pandas as pd
import altair as alt
import streamlit as st
from config.settings import ROOT, DB_PATH, WEIGHTS
from database.repository import HistoryRepository, owner_hash
from modules.resume_parser import extract_text, parse_resume
from modules.resume_analyzer import analyze_resume
from modules.job_parser import parse_job, correct_skills
from modules.skill_extractor import taxonomy
from modules.matching_engine import match_resume, compare_jobs
from modules.skill_gap_analyzer import analyze_gaps
from modules.roadmap_generator import generate_roadmap
from modules.project_recommender import recommend_projects
from modules.report_generator import generate_report
from utils.validators import ValidationError
from ui.components import chips, percent, score_details


def initialize_session():
    st.session_state.setdefault("history_key", secrets.token_urlsafe(32))
    st.session_state.setdefault("comparison_jobs", [])
    st.session_state.setdefault("weights", dict(WEIGHTS))


def go(page):
    st.session_state.navigation = page


def heading(kicker, title, subtitle):
    st.markdown(f'<div class="eyebrow">{kicker}</div>', unsafe_allow_html=True)
    st.title(title)
    st.caption(subtitle)


def history_rows():
    try:
        return HistoryRepository(DB_PATH).list(st.session_state.history_key)
    except (sqlite3.Error, OSError, ValidationError):
        st.warning(
            "History is unavailable. Check that the local database directory is writable. Analysis still works."
        )
        return []


def require_resume():
    if "resume" not in st.session_state:
        st.info("Start with a resume to unlock this workspace.")
        st.button("Open Resume Analyzer", on_click=go, args=("Resume Analyzer",))
        return False
    return True


def require_match():
    if not require_resume():
        return False
    if "result" not in st.session_state:
        st.info("Analyze a job description in Job Matcher to see a tailored plan.")
        st.button("Open Job Matcher", on_click=go, args=("Job Matcher",))
        return False
    return True


def dashboard():
    heading(
        "YOUR NEXT CHAPTER",
        "Your career, with a clearer direction.",
        "An evidence-based workspace for your next internship or graduate role.",
    )
    st.markdown(
        '<div class="hero"><div class="eyebrow">FROM RESUME TO READINESS</div><h2>Know what you bring.<br>See what to build next.</h2><p>Connect your experience to a real job description. Understand the evidence, strengthen your resume, and turn the gaps into a practical learning plan.</p></div>',
        unsafe_allow_html=True,
    )
    resume = st.session_state.get("resume")
    result = st.session_state.get("result")
    rows = history_rows()
    cols = st.columns(4)
    cols[0].metric(
        "Basic resume checks",
        f"{sum(c['passed'] for c in st.session_state['review']['checks'])} / {len(st.session_state['review']['checks'])}"
        if resume
        else "—",
    )
    cols[1].metric(
        "Role compatibility", f"{result['score']:.1f}/100" if result and result["score"] is not None else "—"
    )
    cols[2].metric("Required evidence gaps", len(result["required_missing"]) if result else "—")
    cols[3].metric("Saved analyses", len(rows))
    st.write("")
    left, right = st.columns([1.65, 1])
    with left:
        with st.container(border=True):
            st.subheader("Your next steps")
            for number, title, detail, page in [
                (
                    "01",
                    "Review your resume",
                    "Upload a document and check the extracted details.",
                    "Resume Analyzer",
                ),
                (
                    "02",
                    "Find your role fit",
                    "Compare your evidence with the skills a job asks for.",
                    "Job Matcher",
                ),
                (
                    "03",
                    "Build a focused plan",
                    "Work through a 7-day or 30-day learning roadmap.",
                    "Learning Roadmap",
                ),
            ]:
                a, b = st.columns([4, 1])
                a.markdown(f"**{number} · {title}**")
                a.caption(detail)
                b.button("Open", key=f"quick_{number}", on_click=go, args=(page,), width="stretch")
    with right:
        with st.container(border=True):
            st.subheader("Placement preparation")
            steps = [
                ("Resume reviewed", bool(resume)),
                ("Target role analyzed", bool(result)),
                ("Summary saved", bool(rows)),
            ]
            for label, done in steps:
                st.write(f"{'✓' if done else '○'} {label}")
            st.progress(sum(done for _, done in steps) / len(steps))
            st.caption(
                "Workflow progress only. This is not a measure of hiring readiness or interview performance."
            )
    st.subheader("Recent analyses")
    if rows:
        st.dataframe(
            pd.DataFrame(
                [
                    {"Role": r["title"], "Compatibility": r["score"], "Analyzed (UTC)": r["created_at"][:19]}
                    for r in rows[:5]
                ]
            ),
            hide_index=True,
            width="stretch",
        )
    else:
        st.info("Your workspace is ready. Analyze a role and choose Save summary to build your history.")


def resume_page():
    heading(
        "01 / RESUME INTELLIGENCE",
        "Start with your story.",
        "PDF, DOCX, TXT, or pasted text. Documents stay in session memory and are not saved to history.",
    )
    upload = st.file_uploader("Upload resume", type=["pdf", "docx", "txt"], key="resume_upload")
    if upload and st.button("Extract uploaded document", type="primary"):
        try:
            with st.spinner("Reading your document…"):
                st.session_state.resume_input = extract_text(upload.name, upload.getvalue())
            st.success("Text extracted. Review it below, then analyze the resume.")
        except ValidationError as exc:
            st.error(str(exc))
    if st.button("Load synthetic sample resume"):
        st.session_state.resume_input = (ROOT / "data/sample_resumes/student.txt").read_text(encoding="utf-8")
    text = st.text_area(
        "Resume text — review or edit before analysis", height=290, key="resume_input", max_chars=100_000
    )
    if st.button("Analyze resume", type="primary"):
        try:
            with st.spinner("Reviewing sections and technical evidence…"):
                resume = parse_resume(text)
                for key in ("result", "gaps", "comparison_results", "saved_id", "report_bytes"):
                    st.session_state.pop(key, None)
                st.session_state.resume = resume
                st.session_state.review = analyze_resume(resume)
            st.success("Resume analyzed. Review the extracted information before matching a role.")
        except ValidationError as exc:
            st.error(str(exc))
    if "resume" not in st.session_state:
        return
    resume, review = st.session_state.resume, st.session_state.review
    if text.strip() != resume["text"]:
        st.warning(
            "The editor has changed. Analyze resume again to apply the changes; the results below use the previous analyzed text."
        )
    cols = st.columns(3)
    cols[0].metric(
        "Basic checks passed", f"{sum(c['passed'] for c in review['checks'])} of {len(review['checks'])}"
    )
    st.caption("Passing these basic checks is not an overall resume-quality rating or ATS prediction.")
    cols[1].metric("Catalog skills", len(resume["skills"]))
    cols[2].metric("Words", review["word_count"])
    st.caption(review["formatting_note"])
    with st.expander("Review extracted information", expanded=True):
        st.json(
            {
                "Candidate name (tentative)": resume["candidate_name"],
                "Email": resume["emails"],
                "Phone": resume["phones"],
                "College": resume["colleges"],
                "Degree levels": resume["degrees"],
                "Grades": resume["grades"],
                "Education": resume["education"],
                "Projects": resume["projects"],
                "Internships / experience": resume["experience"],
                "Certifications": resume["certifications"],
            },
            expanded=False,
        )
        st.caption(
            "Only source text is extracted. Name and section detection are heuristic. Correct the text above and reanalyze if needed."
        )
        chips(resume["skills"], "good")
        languages = [s for s in resume["skills"] if taxonomy()[s]["category"] == "Programming languages"]
        st.write("Programming languages: " + (", ".join(languages) or "Not identified"))
    st.subheader("A stronger resume, section by section")
    st.dataframe(pd.DataFrame(review["checks"]), hide_index=True, width="stretch")
    st.caption(review["experience_note"])
    with st.expander("Bullet clarity and repeated statements"):
        for item in review["weak_bullets"]:
            st.text(item["bullet"])
            st.write(" ".join(item["suggestions"]))
        st.write("Repeated statements:", review["repeated_phrases"] or "None detected")
    st.button("Continue to Job Matcher", on_click=go, args=("Job Matcher",))


def matcher_page():
    heading(
        "02 / ROLE COMPATIBILITY",
        "Find the evidence behind your fit.",
        "Extract requirements, correct the skill lists, then inspect each score component.",
    )
    if not require_resume():
        return
    with st.form("job_form"):
        a, b = st.columns(2)
        title = a.text_input("Job title", "Backend Developer Intern", max_chars=120)
        company = b.text_input("Company (optional)", max_chars=120)
        level = a.selectbox("Experience level", ["Internship", "Entry level", "Experienced"])
        category = b.selectbox(
            "Job category", ["Software Engineering", "Backend", "Data Analytics", "Machine Learning", "Other"]
        )
        description = st.text_area(
            "Job description",
            value=(ROOT / "data/sample_jobs/backend.txt").read_text(),
            height=210,
            max_chars=100_000,
        )
        st.caption("A synthetic example is prefilled. Replace it with your target description.")
        submitted = st.form_submit_button("Extract job requirements")
    if submitted:
        try:
            st.session_state.job = parse_job(description, title, company, level, category)
            for key in ("result", "gaps", "saved_id", "required_skills", "preferred_skills"):
                st.session_state.pop(key, None)
        except ValidationError as exc:
            st.error(str(exc))
    if "job" not in st.session_state:
        return
    job = st.session_state.job
    st.subheader("Review the extracted requirements")
    st.caption(
        "Skills without a preferred marker default to required. Compound or ambiguous requirements need your review. Changes to the form above apply only after Extract job requirements."
    )
    with st.form("skills_form"):
        required = st.multiselect(
            "Required skills", list(taxonomy()), default=job["required"], key="required_skills"
        )
        preferred = st.multiselect(
            "Preferred skills", list(taxonomy()), default=job["preferred"], key="preferred_skills"
        )
        with st.expander("Configure scoring weights"):
            weights = {
                name: st.number_input(
                    f"{name.title()} weight",
                    min_value=0,
                    max_value=100,
                    value=int(weight * 100),
                    step=5,
                    key=f"weight_{name}",
                )
                / 100
                for name, weight in WEIGHTS.items()
            }
            st.caption(
                "Positive weights are normalized over available components. All-zero weights are invalid."
            )
        run = st.form_submit_button("Analyze compatibility", type="primary")
    with st.expander("Education, experience, and skill categories"):
        st.write("Education requirements", job["education_requirements"] or "Not specified")
        st.write("Experience requirements", job["experience_requirements"] or "Not specified")
        st.json(job["categories"])
        st.caption(
            "Degree level is scored. Subject requirements, equivalent experience, and years of experience need human review."
        )
    if run:
        try:
            with st.spinner("Comparing technical evidence…"):
                job = correct_skills(job, required, preferred)
                result = match_resume(st.session_state.resume, job, weights)
                st.session_state.update(
                    job=job,
                    result=result,
                    gaps=analyze_gaps(result, job),
                    weights=weights,
                    analyzed_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                )
                st.session_state.pop("saved_id", None)
                st.session_state.pop("comparison_results", None)
        except ValidationError as exc:
            st.error(str(exc))
    if "result" not in st.session_state:
        return
    result = st.session_state.result
    st.subheader("Your compatibility report")
    score_details(result)
    a, b = st.columns(2)
    with a:
        if st.button("Save summary to history", disabled="saved_id" in st.session_state):
            try:
                st.session_state.saved_id = HistoryRepository(DB_PATH).save(
                    st.session_state.history_key, st.session_state.job, result
                )
                st.success(
                    "Summary saved. Resume text, identity, company, and raw job description were not stored."
                )
            except (sqlite3.Error, OSError, ValidationError):
                st.error("Could not save history. Verify that the database directory is writable.")
        st.caption(
            "Saves role title, date, score, weights, and skill statuses. Keep personal information out of role titles."
        )
    with b:
        report = generate_report(
            st.session_state.resume,
            st.session_state.job,
            result,
            st.session_state.review,
            generate_roadmap(st.session_state.gaps),
            st.session_state.analyzed_at,
        )
        st.download_button("Download PDF report", report, "careerlens-report.pdf", "application/pdf")
    st.button("Explore skill gaps", on_click=go, args=("Skill Gap Analysis",))


def gaps_page():
    heading(
        "03 / SKILL EVIDENCE",
        "Turn unknowns into next steps.",
        "A missing resume mention does not mean you lack a skill. Add evidence when you already know it.",
    )
    if not require_match():
        return
    gaps = st.session_state.gaps
    statuses = ["Demonstrated", "Mentioned only", "Missing required evidence", "Missing preferred evidence"]
    counts = pd.DataFrame(
        {"Evidence": statuses, "Skills": [sum(g["status"] == s for g in gaps) for s in statuses]}
    )
    chart = (
        alt.Chart(counts)
        .mark_bar(cornerRadiusEnd=4)
        .encode(
            x=alt.X("Skills:Q", axis=alt.Axis(tickMinStep=1)),
            y=alt.Y("Evidence:N", sort=statuses, axis=alt.Axis(labelLimit=250, title=None)),
            color=alt.Color(
                "Evidence:N",
                scale=alt.Scale(domain=statuses, range=["#236B58", "#C58D25", "#BC514A", "#CF7866"]),
                legend=None,
            ),
            tooltip=["Evidence", "Skills"],
        )
        .properties(height=180)
    )
    st.altair_chart(chart, width="stretch")
    selection = st.multiselect("Filter evidence status", statuses, default=statuses)
    for row in gaps:
        if row["status"] in selection:
            with st.expander(f"{row['skill']} · {row['status']} · {row['priority']}"):
                st.write(row["why"])
                st.write("Learning topics: " + ", ".join(row["topics"]))
                st.write("Practice: " + row["exercise"])
                for line in row["evidence"]:
                    st.text(line)
                if not row["evidence"]:
                    st.caption("No positive mention was found in the analyzed resume.")
    st.caption(
        "Demonstrated = action-based project/experience statement with at least six words. Mentioned only = listed elsewhere without this context. Neither verifies proficiency."
    )


def comparison_page():
    heading(
        "04 / OPPORTUNITY EXPLORER",
        "Compare roles on the same evidence.",
        "Compare up to five descriptions using your current resume and the same configured weights.",
    )
    if not require_resume():
        return
    if st.button("Load four synthetic job examples"):
        st.session_state.comparison_jobs = [
            parse_job((ROOT / f"data/sample_jobs/{name}.txt").read_text(), title)
            for name, title in [
                ("backend", "Backend Developer Intern"),
                ("analyst", "Data Analyst Intern"),
                ("sde", "SDE Intern"),
                ("python", "Python Developer Intern"),
            ]
        ]
        st.session_state.pop("comparison_results", None)
    with st.form("comparison_add"):
        title = st.text_input("Comparison job title", max_chars=120)
        text = st.text_area("Comparison job description", max_chars=100_000)
        if st.form_submit_button("Add role", disabled=len(st.session_state.comparison_jobs) >= 5):
            try:
                st.session_state.comparison_jobs.append(parse_job(text, title))
                st.session_state.pop("comparison_results", None)
            except ValidationError as exc:
                st.error(str(exc))
    for index, job in enumerate(st.session_state.comparison_jobs):
        with st.expander(f"Review role {index + 1}: {job['title']}"):
            st.write("Required: " + ", ".join(job["required"]))
            st.write("Preferred: " + ", ".join(job["preferred"]))
    if st.button("Clear comparison roles"):
        st.session_state.comparison_jobs = []
        st.session_state.pop("comparison_results", None)
        st.rerun()
    if st.button("Compare roles", type="primary", disabled=not st.session_state.comparison_jobs):
        st.session_state.comparison_results = compare_jobs(
            st.session_state.resume, st.session_state.comparison_jobs, st.session_state.weights
        )
    if "comparison_results" in st.session_state:
        rows = st.session_state.comparison_results
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Priority": r["priority"],
                        "Job title": r["job"]["title"],
                        "Compatibility / 100": r["result"]["score"],
                        "Required coverage": percent(r["result"]["components"]["required"]),
                        "Project relevance": percent(r["result"]["components"]["projects"]),
                        "Missing required evidence": ", ".join(r["result"]["required_missing"]),
                        "Limited evidence": r["result"]["limited"],
                    }
                    for r in rows
                ]
            ),
            hide_index=True,
            width="stretch",
        )
        if rows and rows[0]["result"]["score"] is not None:
            top = rows[0]
            st.write(
                f"Highest evidence compatibility: {top['job']['title']}. Required coverage is {percent(top['result']['components']['required'])}; project coverage is {percent(top['result']['components']['projects'])}."
            )
        st.caption(
            "Ranking is a preparation aid. Jobs with different or sparse requirements may not be directly comparable. Ties preserve input order, not a meaningful preference."
        )


def roadmap_page():
    heading(
        "05 / YOUR LEARNING PLAN",
        "Make your next week count.",
        "A practical sequence built from your current evidence gaps. Adjust the pace to what you already know.",
    )
    if not require_match():
        return
    days = st.radio("Plan duration", [7, 30], horizontal=True, format_func=lambda d: f"{d}-day plan")
    plan = generate_roadmap(st.session_state.gaps, days)
    if not plan:
        st.success(
            "No target evidence gaps were found. Practice explaining and testing your existing projects."
        )
    else:
        st.dataframe(pd.DataFrame(plan), hide_index=True, width="stretch")
        backlog = sorted(
            {g["skill"] for g in st.session_state.gaps if g["priority"] != "Maintain"}
            - {p["skill"] for p in plan}
        )
        if backlog:
            st.info(
                "Beyond this plan's capacity: " + ", ".join(backlog) + ". Continue these in the next cycle."
            )
        st.download_button(
            "Download roadmap CSV",
            pd.DataFrame(plan).to_csv(index=False).encode(),
            "careerlens-roadmap.csv",
            "text/csv",
        )
        with st.expander("Track practice in this session"):
            completed = [
                st.checkbox(
                    f"Day {step['day']}: {step['skill']}",
                    key=f"done_{st.session_state.analyzed_at}_{days}_{step['day']}",
                )
                for step in plan
            ]
            st.progress(
                sum(completed) / len(completed),
                text=f"{sum(completed)} of {days} practice days marked complete",
            )
            st.caption(
                "Self-reported session progress; not a verified course completion or persisted credential."
            )
    st.subheader("Projects with a purpose")
    for project in recommend_projects(st.session_state.gaps, st.session_state.resume["projects"]):
        with st.container(border=True):
            st.subheader(project["title"])
            st.caption(f"{project['difficulty']} · {project['mode']}")
            st.write(project["problem"])
            chips(project["addresses"], "partial")
            st.write("Suggested stack: " + ", ".join(project["stack"]))
            st.write("Features: " + "; ".join(project["features"]))
            st.write("Concepts to demonstrate: " + ", ".join(project["concepts"]))
            st.write(project["guidance"])


def history_page():
    heading(
        "06 / ANALYSIS HISTORY",
        "Your preparation, over time.",
        "Only summaries you explicitly save appear here. SQLite is local; hosted disk storage is not guaranteed durable.",
    )
    with st.expander("Keep or restore your private history key"):
        st.caption(
            "This secret grants access to your saved summaries. Copy it before closing the session. Do not share it. Only its SHA-256 hash is stored in SQLite. This is a recovery capability, not an account system."
        )
        st.text_input(
            "Current recovery key", value=st.session_state.history_key, type="password", disabled=True
        )
        st.download_button(
            "Download history recovery key",
            st.session_state.history_key,
            "careerlens-history-key.txt",
            "text/plain",
        )
        st.caption(
            "Store this key privately. It grants access to your saved summaries while the database exists."
        )
        with st.form("restore_history"):
            key = st.text_input("Restore with a saved recovery key", type="password")
            if st.form_submit_button("Restore history"):
                try:
                    owner_hash(key)
                    st.session_state.history_key = key
                    st.rerun()
                except ValidationError as exc:
                    st.error(str(exc))
    rows = history_rows()
    if not rows:
        st.info("No saved analyses for this history key. Use Save summary to history after matching a role.")
    for row in rows:
        with st.expander(
            f"{row['title']} · {row['score'] if row['score'] is not None else 'N/A'}/100 · {row['created_at'][:19]} UTC"
        ):
            st.caption(f"Analysis {row['id']} · Algorithm {row['algorithm_version']}")
            st.dataframe(pd.DataFrame(row["skills"]), hide_index=True, width="stretch")
            st.dataframe(pd.DataFrame(row["components"]), hide_index=True, width="stretch")
            confirm = st.checkbox("Confirm permanent deletion of this summary", key=f"confirm_{row['id']}")
            if st.button("Delete analysis", key=f"delete_{row['id']}", disabled=not confirm):
                try:
                    HistoryRepository(DB_PATH).delete(st.session_state.history_key, row["id"])
                    if st.session_state.get("saved_id") == row["id"]:
                        st.session_state.pop("saved_id", None)
                    st.rerun()
                except (sqlite3.Error, OSError):
                    st.error("Deletion failed. Check database permissions and try again.")


def about_page():
    heading(
        "BUILT TO BE UNDERSTOOD",
        "Explainable. Practical. Yours.",
        "A CSE portfolio implementation of document parsing, deterministic NLP, and evidence-based preparation.",
    )
    st.markdown("""CareerLens AI uses a curated technical skill catalog, bounded document parsing, TF-IDF vectorization, cosine similarity, and transparent rules. **There is no trained hiring model or external AI API.**

The default score combines required skill coverage (40%), preferred coverage (15%), technical text similarity (20%), project evidence (15%), and degree-level relevance (10%). Missing job requirements make a component unavailable and redistribute its weight. A missing resume mention gives zero evidence for that requirement.

**Privacy:** uploaded files and extracted text stay in server session memory. When hosted, the server receives that data. Saving history stores only role metadata, scores, and skill statuses; raw resume text, contact details, company, and raw job descriptions are omitted. Your recovery key isolates history. The database administrator can read stored summaries. Closing or clearing the session removes UI access to in-memory content; this is not a guarantee of immediate secure memory erasure.

**Fairness:** names, age, gender, religion, caste, photographs, institutions, grades, and addresses do not enter the scoring inputs. Degree level is used only when stated by the job. This design reduces specific sources of bias; it does not prove fairness for every user.

**Limits:** English technical vocabulary; finite catalog; heuristic section/negation detection; selectable-text PDFs only; no OCR, employer ATS integration, proficiency verification, or hiring prediction. Formatting feedback is limited to extracted text. Degree subject and experience requirements need human review. PDF exports use a Latin font and may replace unsupported characters.

**History on hosting:** SQLite lives on the app server. Restarts, redeploys, or infrastructure changes may discard it. Download reports and keep your recovery key; neither is a cloud backup. There is no fake login or claim of durable multi-user accounts.
""")
    st.write(
        "Documentation: README.md, docs/ARCHITECTURE.md, docs/HOD_EVALUATION.md, docs/VIVA_QA.md, docs/DEMO_SCRIPTS.md, docs/ENGINEERING_REPORT.md"
    )


PAGES = {
    "Dashboard": dashboard,
    "Resume Analyzer": resume_page,
    "Job Matcher": matcher_page,
    "Skill Gap Analysis": gaps_page,
    "Job Comparison": comparison_page,
    "Learning Roadmap": roadmap_page,
    "Analysis History": history_page,
    "About Project": about_page,
}
