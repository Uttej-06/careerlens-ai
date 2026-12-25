from datetime import datetime, timezone
from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


def generate_report(
    resume: dict, job: dict, result: dict, review: dict, roadmap: list[dict], analyzed_at: str | None = None
) -> bytes:
    """Build in memory; omit candidate identity, contact details, and raw evidence."""
    output = BytesIO()
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="SmallCell", fontSize=9, leading=13, alignment=TA_LEFT))

    def p(value, style="BodyText"):
        # Core PDF font covers Latin scripts. Replace unsupported glyphs predictably.
        text = str(value).encode("cp1252", errors="replace").decode("cp1252")
        return Paragraph(escape(text).replace("\n", "<br/>"), styles[style])

    story = [
        p("CareerLens AI", "Title"),
        p("Resume intelligence / Personal preparation report", "Heading2"),
        p(f"Analysis date (UTC): {analyzed_at or datetime.now(timezone.utc).isoformat(timespec='seconds')}"),
        p(f"Target role: {job['title']}"),
        p(f"Algorithm: {result['algorithm_version']}"),
        Spacer(1, 12),
        p("Resume summary", "Heading2"),
        p(
            f"{len(resume['skills'])} catalog skills identified. Degree levels: {', '.join(resume['degrees']) or 'not identified'}. Basic checks passed: {sum(c['passed'] for c in review['checks'])} of {len(review['checks'])}; not an overall quality rating."
        ),
        p(
            f"Compatibility: {result['score'] if result['score'] is not None else 'Unavailable'}/100",
            "Heading2",
        ),
        p(result["disclaimer"]),
        p("Score breakdown", "Heading2"),
    ]
    rows = [[p("Component", "SmallCell"), p("Score", "SmallCell"), p("Effective weight", "SmallCell")]]
    for name, value in result["components"].items():
        rows.append(
            [
                p(name.title(), "SmallCell"),
                p("N/A" if value is None else f"{100 * value:.1f}%", "SmallCell"),
                p(f"{100 * result['effective_weights'][name]:.1f}%", "SmallCell"),
            ]
        )
    table = Table(rows, colWidths=[240, 100, 130], repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E9F3EF")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
                ("LINEBELOW", (0, 0), (-1, 0), 0.5, colors.HexColor("#236B58")),
            ]
        )
    )
    story.append(table)
    story.append(
        p(
            "Formula: 100 × sum(component × active weight) / sum(active weights). Unavailable components are excluded. Technical similarity uses only canonical skill tokens; protected and contact information are excluded."
        )
    )
    for label, key in [
        ("Required skills matched", "required_matched"),
        ("Required evidence missing", "required_missing"),
        ("Preferred skills matched", "preferred_matched"),
        ("Preferred evidence missing", "preferred_missing"),
    ]:
        story.extend([p(label, "Heading3"), p(", ".join(result[key]) or "None")])
    story.extend([p("Resume improvements", "Heading2"), p(review["formatting_note"])])
    story.extend(p(suggestion) for suggestion in review["suggestions"])
    story.append(p("Learning roadmap", "Heading2"))
    story.extend(p(f"Day {step['day']} / {step['skill']}: {step['task']}") for step in roadmap)
    if not roadmap:
        story.append(
            p(
                "No target skill evidence gaps were identified. Validate depth through practice and interviews."
            )
        )

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748B"))
        canvas.drawString(
            42, 25, "CareerLens AI | Heuristic evidence review | Private candidate details omitted"
        )
        canvas.drawRightString(550, 25, str(doc.page))
        canvas.restoreState()

    SimpleDocTemplate(
        output,
        title="CareerLens AI analysis",
        author="CareerLens AI",
        rightMargin=42,
        leftMargin=42,
        topMargin=40,
        bottomMargin=45,
    ).build(story, onFirstPage=footer, onLaterPages=footer)
    return output.getvalue()
