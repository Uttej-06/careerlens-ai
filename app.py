"""CareerLens AI entry point. Business rules live in modules/, not in the UI."""

import streamlit as st
from config.settings import ROOT
from ui.pages import PAGES, initialize_session

st.set_page_config(page_title="CareerLens AI", page_icon="◈", layout="wide", initial_sidebar_state="auto")
st.markdown(
    f"<style>{(ROOT / 'assets/style.css').read_text(encoding='utf-8')}</style>", unsafe_allow_html=True
)
initialize_session()
with st.sidebar:
    st.markdown(
        '<div class="brand"><span class="brand-mark">C</span>CareerLens <span style="color:#236b58">AI</span></div>',
        unsafe_allow_html=True,
    )
    st.caption("YOUR PLACEMENT WORKSPACE")
    page = st.radio("Navigation", list(PAGES), key="navigation", label_visibility="collapsed")
    st.divider()
    st.caption("EXPLAINABLE BY DESIGN")
    st.caption("Local NLP · No API keys · Evidence-led feedback")
    if st.button("Clear resume from this session", width="stretch"):
        for key in list(st.session_state):
            if key != "history_key":
                del st.session_state[key]
        st.rerun()
    st.caption("Clearing session data keeps saved summaries. Delete those in Analysis History.")
PAGES[page]()
st.divider()
st.caption("CareerLens AI  /  Analyze Your Resume. Understand Your Gaps. Get Placement Ready.")
