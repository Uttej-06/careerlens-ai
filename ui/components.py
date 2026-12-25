from html import escape
import pandas as pd
import streamlit as st


def chips(skills, kind=""):
    if not skills:
        st.caption("None identified")
        return
    st.markdown(
        '<div class="chips">'
        + "".join(f'<span class="chip {kind}">{escape(s)}</span>' for s in skills)
        + "</div>",
        unsafe_allow_html=True,
    )


def percent(value):
    return "N/A" if value is None else f"{value * 100:.0f}%"


def score_details(result):
    cols = st.columns(4)
    cols[0].metric("Compatibility", "N/A" if result["score"] is None else f"{result['score']:.1f}/100")
    cols[1].metric("Required coverage", percent(result["components"]["required"]))
    cols[2].metric("Project evidence", percent(result["components"]["projects"]))
    cols[3].metric("Missing required", len(result["required_missing"]))
    st.caption(result["disclaimer"])
    if result["limited"]:
        st.warning(
            "Limited scoring evidence: fewer than three target skills or no required skills. Review the extracted requirements before interpreting this score."
        )
    left, right = st.columns(2)
    with left:
        st.markdown("#### Required skills matched")
        chips(result["required_matched"], "good")
        st.markdown("#### Preferred skills matched")
        chips(result["preferred_matched"], "good")
    with right:
        st.markdown("#### Required evidence missing")
        chips(result["required_missing"], "missing")
        st.markdown("#### Preferred evidence missing")
        chips(result["preferred_missing"], "missing")
    with st.expander("How this score is calculated", expanded=True):
        frame = pd.DataFrame(
            [
                {
                    "Component": name.title(),
                    "Score": percent(value),
                    "Effective weight": percent(result["effective_weights"][name]),
                    "Contribution / 100": round(100 * (value or 0) * result["effective_weights"][name], 2),
                    "Reason": result["reasons"][name],
                }
                for name, value in result["components"].items()
            ]
        )
        st.dataframe(frame, hide_index=True, width="stretch")
        st.caption(
            "Score = 100 × Σ(weight × component) / Σ(active weights). Unavailable inputs are excluded. Technical TF-IDF similarity uses deduplicated canonical skill tokens only. Role keyword coverage is shown separately to avoid counting it again."
        )
        st.caption(
            f"Role keyword coverage: {percent(result['role_keyword_coverage'])}. Degree matching checks level only. Experience requirements and degree discipline need human review."
        )
    with st.expander("Source evidence from your resume"):
        for skill, lines in result["evidence"].items():
            st.write(skill)
            for line in lines[:3]:
                st.text(line)
