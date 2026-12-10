#Streamlit app

import streamlit as st
import os

st.write("Environment key exists:",
         bool(os.getenv("GROQ_API_KEY")))

st.write("Streamlit secret exists:",
         "GROQ_API_KEY" in st.secrets)

st.write("Tavily secret exists:",
         "TAVILY_API_KEY" in st.secrets)

from pipeline import run_research_pipeline



from pipeline import run_research_pipeline

st.set_page_config(page_title="Research", page_icon="◦", layout="centered")

# ---------- style ----------
INK = "#17212B"
MUTED = "#64748B"
LINE = "#E2E8F0"
PAPER = "#F5F7FA"
ACCENT = "#315C8C"

st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&family=DM+Sans:wght@400;500&display=swap');

#MainMenu, footer, header, [data-testid="stHeader"], [data-testid="stDecoration"],
[data-testid="stToolbar"] {{ display: none !important; }}

html, body, .stApp {{ background: {PAPER}; color: {INK}; }}
[data-testid="stAppViewContainer"] {{
    background:
        radial-gradient(ellipse at 50% 0%, #E9F0F8 0%, transparent 42%),
        {PAPER};
}}
.block-container {{ max-width: 760px; padding-top: 4.5rem; padding-bottom: 5rem; }}

html, body, button, input, label, .stTabs [role="tab"] {{
    font-family: 'DM Sans', sans-serif;
}}

.title {{
    font-family: 'Newsreader', Georgia, serif;
    font-size: clamp(2.8rem, 7vw, 4.2rem);
    font-weight: 400;
    letter-spacing: -0.045em;
    line-height: 1.04;
    color: {INK};
}}
.sub {{ color: {MUTED}; font-size: 1.05rem; line-height: 1.65; margin: 0.8rem 0 2rem; }}
.eyebrow {{
    color: {ACCENT};
    font-size: 0.76rem;
    font-weight: 600;
    letter-spacing: 0.13em;
    text-transform: uppercase;
    margin-bottom: 0.9rem;
}}

/* report text reads like a printed page */
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li {{
    font-family: 'Newsreader', Georgia, serif;
    font-size: 1.14rem;
    line-height: 1.7;
    color: {INK};
}}
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3 {{
    font-family: 'Newsreader', Georgia, serif;
    font-weight: 500;
    letter-spacing: -0.01em;
    color: {INK};
}}
[data-testid="stMarkdownContainer"] a {{ color: {ACCENT}; }}

/* search controls */
[data-testid="stTextInput"] label {{
    color: {INK};
    font-size: 0.88rem;
    font-weight: 600;
    margin-bottom: 0.45rem;
}}
[data-testid="stTextInput"] input {{
    min-height: 3.25rem;
    background: #FFFFFF;
    color: {INK};
    border: 1px solid {LINE};
    border-radius: 0.65rem;
    font-size: 1rem;
    padding: 0.65rem 0.9rem;
    box-shadow: 0 1px 2px #17212B0A;
}}
[data-testid="stTextInput"] input::placeholder {{ color: #78879A; opacity: 1; }}
[data-testid="stTextInput"] input:focus {{
    border-color: {ACCENT};
    box-shadow: 0 0 0 3px #315C8C20;
}}

/* button */
[data-testid="stFormSubmitButton"] button,
[data-testid="stButton"] button,
[data-testid="stDownloadButton"] button {{
    min-height: 3.25rem;
    background: {INK};
    color: #FFFFFF;
    border: 1px solid {INK};
    border-radius: 0.65rem;
    padding: 0.55rem 1.2rem;
    font-weight: 600;
    transition: background 150ms ease, transform 150ms ease, box-shadow 150ms ease;
}}
[data-testid="stFormSubmitButton"] button p,
[data-testid="stButton"] button p,
[data-testid="stDownloadButton"] button p {{ color: inherit; }}
[data-testid="stFormSubmitButton"] button:hover,
[data-testid="stButton"] button:hover,
[data-testid="stDownloadButton"] button:hover {{
    background: {ACCENT};
    border-color: {ACCENT};
    color: #FFFFFF;
    box-shadow: 0 5px 14px #315C8C30;
    transform: translateY(-1px);
}}
[data-testid="stDownloadButton"] button {{
    background: #FFFFFF;
    color: {INK};
    border-color: {LINE};
}}

.workflow-note {{
    color: {MUTED};
    font-size: 0.84rem;
    margin: 1rem 0 2.5rem;
}}

/* progress list */
.steps {{ margin: 2rem 0; }}
.step {{ display: flex; gap: 0.8rem; padding: 0.3rem 0; font-size: 0.98rem; color: {MUTED}; }}
.step.now {{ color: {INK}; }}
.step.done {{ color: {MUTED}; }}
.mark {{ width: 1rem; text-align: center; }}
.step.now .mark {{ color: {ACCENT}; animation: pulse 1.2s ease-in-out infinite; }}
@keyframes pulse {{ 50% {{ opacity: 0.25; }} }}
@media (prefers-reduced-motion: reduce) {{ .step.now .mark {{ animation: none; }} }}

/* tabs */
.stTabs [data-baseweb="tab-list"] {{
    display: inline-flex;
    gap: 0.25rem;
    padding: 0.3rem;
    background: #EAF0F6;
    border: 1px solid #E1E8F0;
    border-radius: 0.8rem;
}}
.stTabs [data-baseweb="tab"] {{
    min-height: 2.5rem;
    padding: 0.45rem 1rem;
    background: transparent;
    border-radius: 0.6rem;
    color: {MUTED};
    transition: background 150ms ease, color 150ms ease, box-shadow 150ms ease;
}}
.stTabs [data-baseweb="tab"]:hover {{ color: {INK}; }}
.stTabs [data-baseweb="tab"] p {{
    color: inherit;
    font-family: 'DM Sans', sans-serif;
    font-size: 0.9rem;
    font-weight: 500;
}}
.stTabs [aria-selected="true"] {{
    background: #FFFFFF;
    color: {INK};
    box-shadow: 0 1px 3px #17212B14;
}}
.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] {{ display: none; }}
.stTabs [data-baseweb="tab-panel"] {{ padding-top: 1.6rem; }}

.stAlert {{ border-radius: 0.65rem; }}
@media (max-width: 640px) {{
    .block-container {{ padding-top: 2.5rem; padding-left: 1.1rem; padding-right: 1.1rem; }}
    [data-testid="stFormSubmitButton"] button {{ width: 100%; }}
}}
</style>
""",
    unsafe_allow_html=True,
)

STEPS = [
    "Searching the web",
    "Reading the best sources",
    "Writing the report",
    "Reviewing the draft",
]


def render_steps(slot, current: int):
    rows = []
    for i, label in enumerate(STEPS):
        if i < current:
            cls, mark = "done", "✓"
        elif i == current:
            cls, mark = "now", "●"
        else:
            cls, mark = "", "○"
        rows.append(
            f'<div class="step {cls}"><span class="mark">{mark}</span>{label}</div>'
        )
    slot.markdown(f'<div class="steps">{"".join(rows)}</div>', unsafe_allow_html=True)


# ---------- page ----------
st.markdown('<div class="eyebrow">Deep Research System</div>', unsafe_allow_html=True)
st.markdown('<div class="title">A clearer view<br>of any topic.</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub">From a question to a sourced report. Four focused steps, one place to explore the findings.</div>',
    unsafe_allow_html=True,
)

with st.form("research_form"):
    search_col, button_col = st.columns([4, 1.25], gap="small")
    with search_col:
        topic = st.text_input(
            "Your research question",
            placeholder="e.g. How will AI change healthcare?",
        )
    with button_col:
        st.markdown("<div style='height: 1.78rem'></div>", unsafe_allow_html=True)
        go = st.form_submit_button("Research")

st.markdown(
    '<div class="workflow-note">Search the web&nbsp;&nbsp; · &nbsp;&nbsp;Read reliable sources&nbsp;&nbsp; · &nbsp;&nbsp;Write and review</div>',
    unsafe_allow_html=True,
)

if go:
    if not topic.strip():
        st.warning("Enter a topic first.")
    else:
        slot = st.empty()
        render_steps(slot, 0)
        try:
            st.session_state["result"] = run_research_pipeline(
                topic.strip(), on_step=lambda i: render_steps(slot, i)
            )
            st.session_state["topic"] = topic.strip()
            slot.empty()
        except Exception as e:
            slot.empty()
            st.error(f"The pipeline stopped during a step: {e}")
            st.session_state.pop("result", None)

result = st.session_state.get("result")
if result:
    report_tab, review_tab, sources_tab = st.tabs(["Report", "Review", "Sources"])

    with report_tab:
        st.markdown(result["final_report"])
        st.download_button(
            "Download report",
            data=result["final_report"],
            file_name=f"{st.session_state.get('topic', 'report')[:40].strip().replace(' ', '_')}.md",
            mime="text/markdown",
        )

    with review_tab:
        st.markdown(result["critic_report"])

    with sources_tab:
        st.markdown(result["search_result"])
        with st.expander("Scraped text"):
            st.markdown(result["scraped_content"])
