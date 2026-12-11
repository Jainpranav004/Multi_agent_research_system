# Requirements Document

## Introduction

Three independent, additive upgrades to an existing multi-agent research system built with Streamlit, LangChain, and Groq. The system orchestrates a four-step pipeline (search → scrape → write → review) and displays results in a tabbed Streamlit UI. All existing functionality must remain intact; no existing prompts, agent architecture, or UI styling may be altered.

## Requirements

### Upgrade 1: Model Configuration Wrapper

#### 1.1 Sidebar model selector

- The sidebar MUST display a `st.selectbox` with the five supported models: `openai/gpt-oss-120b`, `llama-3.3-70b-versatile`, `llama-3.1-8b-instant`, `mixtral-8x7b-32768`, `gemma2-9b-it`.
- The default selection MUST be `openai/gpt-oss-120b`.
- The selected model MUST be passed to `run_research_pipeline()` on each run.

#### 1.2 Sidebar API key input

- The sidebar MUST display a password-masked text input for the Groq API key.
- The key MUST be stored only in `st.session_state`; it MUST NOT be logged, written to disk, or exposed in the UI.
- When the user clears the field between runs, the pipeline MUST fall back to the server-configured key.

#### 1.3 `get_llm()` factory

- `agents.py` MUST export `get_llm(model_name=None, api_key=None) -> ChatGroq`.
- When `model_name` is `None` or omitted, the function MUST use `DEFAULT_MODEL = "openai/gpt-oss-120b"`.
- When `api_key` is `None` or omitted, the function MUST read `GROQ_API_KEY` from the environment / Streamlit Secrets.
- A caller-supplied `api_key` MUST take precedence over the environment value.
- A caller-supplied `model_name` MUST take precedence over `DEFAULT_MODEL`.
- If no key is resolvable, the function MUST raise `ValueError("Groq API key is not configured.")`.

#### 1.4 Pipeline parameter threading

- `run_research_pipeline(topic, on_step, model_name, api_key)` MUST accept the two new optional parameters.
- A single `llm` instance created from those parameters MUST be reused by all four pipeline steps.
- The module-level fallback `writer_chain` and `critic_chain` exports in `agents.py` MUST be preserved for backward compatibility.

---

### Upgrade 2: PDF Report Download

#### 2.1 PDF download button

- The Report tab MUST show a "Download report (PDF)" button alongside the existing Markdown button.
- Clicking the button MUST download a valid PDF file named `<topic>.pdf`.
- If PDF generation raises an exception, the UI MUST show a `st.warning` and the Markdown button MUST remain unaffected.

#### 2.2 `generate_pdf()` function

- `pdf_generator.py` MUST export `generate_pdf(title, report_markdown, summary="", references=None) -> bytes`.
- The PDF MUST include: generation date, report title, full report body, and a references section.
- Every page MUST carry a header (branding + truncated title) and a footer with the page number.
- Markdown heading syntax (`#`, `##`, `###`) MUST be rendered as bold headings; list markers (`-`, `*`, `1.`) MUST be rendered as indented list items; inline bold/italic/code markers MUST be stripped.
- URLs found in `report_markdown` MUST be extracted and listed in the references section when no explicit `references` list is supplied.
- The function MUST use FPDF2 and MUST NOT require external font files.

---

### Upgrade 3: Performance Dashboard

#### 3.1 Timing instrumentation

- `pipeline.py` MUST record the wall-clock duration of each of the four steps.
- `pipeline.py` MUST record the total pipeline wall-clock duration.
- Timing data MUST be returned inside `state["performance"]["steps"]` (list of dicts with `name`, `time_sec`) and `state["performance"]["total_time_sec"]`.

#### 3.2 Token and cost tracking

- For agent steps, `pipeline.py` MUST read `usage_metadata` from the last `AIMessage` and store `tokens_in` and `tokens_out` per step.
- For chain steps where `StrOutputParser` discards metadata, the step MUST record `0` for both token fields.
- `state["performance"]["total_tokens"]` MUST hold the sum of all `tokens_in + tokens_out` across steps.
- `state["performance"]["estimated_cost_usd"]` MUST be calculated as `total_tokens / 1000 * 0.0001`.

#### 3.3 Performance tab UI

- `app.py` MUST render a "Performance" tab alongside Report / Review / Sources.
- The tab MUST show three metric cards: total time (seconds), tokens tracked, estimated cost (USD).
- The tab MUST show a step breakdown table with columns: Step, Time (s), Tokens in, Tokens out.
- Steps where token data is unavailable MUST display `—` instead of `0`.
- A caption MUST explain the limitations of token tracking for chain steps.
