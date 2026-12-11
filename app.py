#Streamlit app

import streamlit as st
import os

from pipeline import run_research_pipeline
from pdf_generator import generate_pdf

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

# ---------- sidebar: model configuration ----------
AVAILABLE_MODELS = [
    "openai/gpt-oss-120b",
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "mixtral-8x7b-32768",
    "gemma2-9b-it",
]

with st.sidebar:
    st.markdown("### ⚙️ Model Configuration")
    st.markdown("---")

    selected_model = st.selectbox(
        "Model",
        options=AVAILABLE_MODELS,
        index=0,
        help="Choose the Groq model to use. Defaults to openai/gpt-oss-120b.",
    )

    user_api_key = st.text_input(
        "Groq API key (optional)",
        type="password",
        placeholder="gsk_...",
        help="Leave blank to use the server-configured key. Your key is stored only in this session and never logged.",
    )

    # Store in session so the key survives reruns within the same session
    if user_api_key:
        st.session_state["user_api_key"] = user_api_key
    elif "user_api_key" not in st.session_state:
        st.session_state["user_api_key"] = None

    st.caption("API keys are session-only and are never saved or logged.")
    st.markdown("---")
    st.caption("Deep Research System")


# ---------- step progress ----------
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
                topic.strip(),
                on_step=lambda i: render_steps(slot, i),
                model_name=selected_model,
                api_key=st.session_state.get("user_api_key"),
            )
            st.session_state["topic"] = topic.strip()
            slot.empty()
        except Exception as e:
            slot.empty()
            st.error(f"The pipeline stopped during a step: {e}")
            st.session_state.pop("result", None)

result = st.session_state.get("result")
if result:
    report_tab, review_tab, sources_tab, perf_tab = st.tabs(
        ["Report", "Review", "Sources", "Performance"]
    )

    # ------------------------------------------------------------------ #
    # Report tab
    # ------------------------------------------------------------------ #
    with report_tab:
        st.markdown(result["final_report"])

        dl_col, pdf_col = st.columns(2, gap="small")

        with dl_col:
            st.download_button(
                "Download report (Markdown)",
                data=result["final_report"],
                file_name=f"{st.session_state.get('topic', 'report')[:40].strip().replace(' ', '_')}.md",
                mime="text/markdown",
            )

        with pdf_col:
            topic_label = st.session_state.get("topic", "Research Report")
            try:
                pdf_bytes = generate_pdf(
                    title=topic_label,
                    report_markdown=result["final_report"],
                )
                st.download_button(
                    "Download report (PDF)",
                    data=pdf_bytes,
                    file_name=f"{topic_label[:40].strip().replace(' ', '_')}.pdf",
                    mime="application/pdf",
                )
            except Exception as pdf_err:
                st.warning(f"PDF generation failed: {pdf_err}")

    # ------------------------------------------------------------------ #
    # Review tab
    # ------------------------------------------------------------------ #
    with review_tab:
        st.markdown(result["critic_report"])

    # ------------------------------------------------------------------ #
    # Sources tab
    # ------------------------------------------------------------------ #
    with sources_tab:
        st.markdown(result["search_result"])
        with st.expander("Scraped text"):
            st.markdown(result["scraped_content"])

    # ------------------------------------------------------------------ #
    # Performance tab
    # ------------------------------------------------------------------ #
    with perf_tab:
        perf = result.get("performance", {})
        if not perf:
            st.info("No performance data available.")
        else:
            # Summary row
            total_time = perf.get("total_time_sec", 0)
            total_tokens = perf.get("total_tokens", 0)
            cost = perf.get("estimated_cost_usd", 0.0)

            m1, m2, m3 = st.columns(3)
            m1.metric("Total time", f"{total_time}s")
            m2.metric("Tokens tracked", f"{total_tokens:,}")
            m3.metric("Est. cost", f"${cost:.5f}")

            st.markdown("---")
            st.markdown("#### Step breakdown")

            steps = perf.get("steps", [])
            if steps:
                # Build a simple table
                col_name, col_time, col_in, col_out = st.columns([2.5, 1.2, 1.2, 1.2])
                col_name.markdown("**Step**")
                col_time.markdown("**Time (s)**")
                col_in.markdown("**Tokens in**")
                col_out.markdown("**Tokens out**")

                for step in steps:
                    c1, c2, c3, c4 = st.columns([2.5, 1.2, 1.2, 1.2])
                    c1.write(step["name"])
                    c2.write(str(step["time_sec"]))
                    t_in = step["tokens_in"]
                    t_out = step["tokens_out"]
                    c3.write(str(t_in) if t_in else "—")
                    c4.write(str(t_out) if t_out else "—")

            st.markdown("---")
            st.caption(
                "Token counts come from Groq response metadata (available on agent steps). "
                "Chain steps (Writer, Critic) return plain strings via StrOutputParser, "
                "so their token counts are not captured here. "
                "Cost estimate uses $0.0001 / 1K tokens and is approximate."
            )
