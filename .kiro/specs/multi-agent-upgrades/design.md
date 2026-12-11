# Design Document

## Overview

The three upgrades are implemented as minimal, non-breaking additions to the existing Python/Streamlit codebase. Each upgrade touches only the files it needs and leaves every other file unchanged.

**Language:** Python 3.11+  
**Key libraries:** Streamlit, LangChain, `langchain-groq`, FPDF2

---

## Architecture

### Existing structure (unchanged)

```
app.py          — Streamlit UI, calls run_research_pipeline()
agents.py       — LLM factory + agent/chain builders
pipeline.py     — Orchestrates 4-step research pipeline
tools.py        — Tavily search + concurrent web scrape tools
pdf_generator.py— (new) PDF generation utility
```

### Change surface per upgrade

| Upgrade | Files modified |
|---------|---------------|
| 1 – Model Config | `agents.py`, `pipeline.py`, `app.py` |
| 2 – PDF Download | `pdf_generator.py` (new), `app.py` |
| 3 – Performance  | `pipeline.py`, `app.py` |

---

## Upgrade 1: Model Configuration Wrapper

### `agents.py` changes

Replace the module-level `llm = ChatGroq(...)` singleton with a factory function.

```python
DEFAULT_MODEL = "openai/gpt-oss-120b"

def get_llm(model_name: str | None = None, api_key: str | None = None) -> ChatGroq:
    resolved_key = api_key or get_api_key("GROQ_API_KEY")
    if not resolved_key:
        raise ValueError("Groq API key is not configured.")
    resolved_model = model_name or DEFAULT_MODEL
    return ChatGroq(model=resolved_model, temperature=0, max_tokens=1024, api_key=resolved_key)
```

Each builder function (`build_search_agent`, `build_scrape_agent`, `build_writer_chain`, `build_critic_chain`) gains an optional `llm` parameter. When called without one they construct a default instance. The module-level `writer_chain` and `critic_chain` are kept as backward-compat exports.

### `pipeline.py` changes

```python
def run_research_pipeline(
    topic: str,
    on_step: Callable | None = None,
    model_name: str | None = None,
    api_key: str | None = None,
) -> dict:
    llm = get_llm(model_name=model_name, api_key=api_key)
    # pass llm to every builder call
```

A single `llm` instance is constructed once and passed to all four builder calls, so all steps use the same model and key.

### `app.py` changes

Sidebar added above the main content area:

```python
AVAILABLE_MODELS = [
    "openai/gpt-oss-120b",
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "mixtral-8x7b-32768",
    "gemma2-9b-it",
]

with st.sidebar:
    selected_model = st.selectbox("Model", AVAILABLE_MODELS, index=0)
    user_api_key = st.text_input("Groq API key (optional)", type="password")
    if user_api_key:
        st.session_state["user_api_key"] = user_api_key
    elif "user_api_key" not in st.session_state:
        st.session_state["user_api_key"] = None
```

The pipeline call becomes:

```python
run_research_pipeline(
    topic.strip(),
    on_step=lambda i: render_steps(slot, i),
    model_name=selected_model,
    api_key=st.session_state.get("user_api_key"),
)
```

---

## Upgrade 2: PDF Report Download

### `pdf_generator.py` (new file)

Uses FPDF2 with only built-in core fonts (`Helvetica`) — no external font files required.

**Public API:**

```python
def generate_pdf(
    title: str,
    report_markdown: str,
    summary: str = "",
    references: list[str] | None = None,
) -> bytes:
```

**Internal structure:**

- `_ReportPDF(FPDF)` subclass — overrides `header()` and `footer()` to inject branded header and page-numbered footer on every page.
- `_cover_block()` — renders date badge, large title, divider line, optional summary.
- `_section_heading()` — renders a section title with an underline rule.
- `_render_body()` — iterates `text.splitlines()`, dispatches to heading/list/paragraph rendering based on leading characters.
- `_render_references()` — numbered list of URLs.
- `_strip_inline_md()` — removes `**bold**`, `*italic*`, `` `code` ``, and `[text](url)` markers.
- `_extract_urls()` — regex extracts bare `https?://...` URLs from text.

**Markdown rendering rules:**

| Input | Output |
|-------|--------|
| `# H1`, `## H2`, `### H3` | Bold heading, font size 13/12/11 |
| `- item`, `* item`, `1. item` | ASCII dash bullet, indented |
| Blank line | 3 mm vertical space |
| Any other line | Regular body paragraph |

### `app.py` changes

In the Report tab, add a second download column:

```python
dl_col, pdf_col = st.columns(2, gap="small")
with dl_col:
    st.download_button("Download report (Markdown)", ...)
with pdf_col:
    try:
        pdf_bytes = generate_pdf(title=topic_label, report_markdown=result["final_report"])
        st.download_button("Download report (PDF)", data=pdf_bytes, ...)
    except Exception as pdf_err:
        st.warning(f"PDF generation failed: {pdf_err}")
```

---

## Upgrade 3: Performance Dashboard

### `pipeline.py` changes

A `performance` dict is built incrementally. Timing uses `time.time()` before and after each step.

```python
performance = {"steps": [], "total_tokens": 0, "estimated_cost_usd": 0.0}
pipeline_start = time.time()

# per step:
step_start = time.time()
# ... invoke ...
step_time = time.time() - step_start
tokens_in, tokens_out = _extract_tokens(result)
performance["steps"].append({
    "name": "Search Agent",
    "time_sec": round(step_time, 2),
    "tokens_in": tokens_in,
    "tokens_out": tokens_out,
})

# totals:
performance["total_time_sec"] = round(time.time() - pipeline_start, 2)
performance["total_tokens"] = sum(s["tokens_in"] + s["tokens_out"] for s in performance["steps"])
performance["estimated_cost_usd"] = round(performance["total_tokens"] / 1000 * 0.0001, 6)
state["performance"] = performance
```

**Token extraction helper:**

```python
def _extract_tokens(result: dict) -> tuple[int, int]:
    try:
        last_msg = result["messages"][-1]
        usage = getattr(last_msg, "usage_metadata", None)
        if usage:
            return usage.get("input_tokens", 0), usage.get("output_tokens", 0)
    except Exception:
        pass
    return 0, 0
```

Chain steps (Writer, Critic) return plain strings from `StrOutputParser`; they cannot supply token metadata, so both fields remain `0`.

### `app.py` changes

Add a fourth tab and render the performance data:

```python
report_tab, review_tab, sources_tab, perf_tab = st.tabs(
    ["Report", "Review", "Sources", "Performance"]
)

with perf_tab:
    perf = result.get("performance", {})
    m1, m2, m3 = st.columns(3)
    m1.metric("Total time", f"{perf['total_time_sec']}s")
    m2.metric("Tokens tracked", f"{perf['total_tokens']:,}")
    m3.metric("Est. cost", f"${perf['estimated_cost_usd']:.5f}")

    # step breakdown table
    for step in perf["steps"]:
        # render row: name | time_sec | tokens_in or "—" | tokens_out or "—"
```

---

## Components and Interfaces

### `get_llm(model_name, api_key) -> ChatGroq`

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_name` | `str \| None` | `None` → `DEFAULT_MODEL` | Groq model identifier |
| `api_key` | `str \| None` | `None` → env / secrets | Groq API key |

Raises `ValueError` if no key can be resolved.

### `build_search_agent(llm) -> AgentExecutor`
### `build_scrape_agent(llm) -> AgentExecutor`
### `build_writer_chain(llm) -> Runnable`
### `build_critic_chain(llm) -> Runnable`

Each builder accepts an optional `llm: ChatGroq | None` parameter. When `None`, they call `get_llm()` with defaults.

### `run_research_pipeline(topic, on_step, model_name, api_key) -> dict`

Returns a dict with keys: `search_result`, `scraped_content`, `final_report`, `critic_report`, `performance`.

### `generate_pdf(title, report_markdown, summary, references) -> bytes`

Returns raw PDF bytes. Raises `fpdf.errors.FPDFException` on rendering errors.

---

## Data Models

### `performance` dict

```python
{
    "total_time_sec": float,          # wall-clock seconds for full pipeline
    "total_tokens": int,              # sum of tokens_in + tokens_out across steps
    "estimated_cost_usd": float,      # total_tokens / 1000 * 0.0001
    "steps": [
        {
            "name": str,              # e.g. "Search Agent"
            "time_sec": float,        # wall-clock seconds for this step
            "tokens_in": int,         # input tokens (0 if unavailable)
            "tokens_out": int,        # output tokens (0 if unavailable)
        },
        # ... one entry per pipeline step
    ],
}
```

### Session state keys

| Key | Type | Lifetime | Description |
|-----|------|----------|-------------|
| `user_api_key` | `str \| None` | Session | User-supplied Groq API key |
| `result` | `dict` | Session | Full pipeline output including `performance` |
| `topic` | `str` | Session | Research topic for file naming |

---

## Error Handling

- **Missing API key**: `get_llm()` raises `ValueError`; `app.py` wraps the pipeline call in `try/except` and shows `st.error`.
- **PDF generation failure**: `app.py` wraps `generate_pdf()` in `try/except` and shows `st.warning`; the Markdown download button is unaffected.
- **Token extraction**: `_extract_tokens()` swallows all exceptions and returns `(0, 0)` so pipeline failures are not caused by missing metadata.

---

## Testing Strategy

- **Unit tests for `get_llm()`**: verify priority rules (user key beats env key, user model beats default) using `unittest.mock.patch`.
- **Unit tests for `generate_pdf()`**: verify the returned value is non-empty bytes starting with `%PDF`; verify URL extraction from sample markdown.
- **Unit tests for `_extract_tokens()`**: verify correct extraction from a mock `AIMessage` with `usage_metadata`; verify `(0, 0)` returned for missing metadata.
- **Integration smoke test**: run the pipeline with a mocked LLM and verify `state["performance"]` contains the expected keys and that `total_time_sec > 0`.

---

## Correctness Properties

### Property 1: API key priority

For any pair `(env_key, user_key)` where both are non-empty strings, `get_llm(api_key=user_key)` MUST use `user_key` and never `env_key`. This is a universal invariant over all valid non-empty string inputs.

**Validates: Requirements 1.3**
