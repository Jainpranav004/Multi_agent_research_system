# Implementation Plan: Multi-Agent System Upgrades

## Overview

Three independent, additive upgrades are applied to the existing Python/Streamlit multi-agent research system. Each upgrade modifies only the files it needs and does not alter any existing prompts, agent architecture, or styling.

The existing codebase already has partial implementations in place. Tasks below address any gaps, verify correctness, and wire everything together.

## Tasks

- [x] 1. Upgrade 1 — Refactor `agents.py` for configurable LLM
  - [x] 1.1 Implement `get_llm()` factory with priority rules
    - Replace the module-level `llm = ChatGroq(...)` singleton with the `get_llm(model_name=None, api_key=None) -> ChatGroq` factory function
    - Implement key priority: caller-supplied `api_key` overrides `GROQ_API_KEY` env/secret
    - Implement model priority: caller-supplied `model_name` overrides `DEFAULT_MODEL = "openai/gpt-oss-120b"`
    - Raise `ValueError("Groq API key is not configured.")` when no key is resolvable
    - _Requirements: 1.3_

  - [x] 1.2 Update agent and chain builders to accept optional `llm` parameter
    - Add `llm: ChatGroq | None = None` to `build_search_agent`, `build_scrape_agent`, `build_writer_chain`, `build_critic_chain`
    - Each builder calls `get_llm()` when `llm is None`
    - Preserve module-level `writer_chain = build_writer_chain()` and `critic_chain = build_critic_chain()` for backward compatibility
    - _Requirements: 1.3, 1.4_

  - [ ]* 1.3 Write unit tests for `get_llm()` priority rules
    - **Property 1: API key priority**
    - **Validates: Requirements 1.3**
    - Use `unittest.mock.patch("os.getenv")` to simulate env key
    - Assert that a caller-supplied key is forwarded to `ChatGroq(api_key=...)`
    - Assert that the env key is used when no caller key is supplied

- [x] 2. Upgrade 1 — Wire model/key config through the pipeline
  - [x] 2.1 Update `run_research_pipeline()` signature and LLM construction
    - Add `model_name: str | None = None` and `api_key: str | None = None` parameters to `run_research_pipeline()`
    - Construct a single `llm = get_llm(model_name=model_name, api_key=api_key)` at the top of the function
    - Pass `llm` to all four builder calls: `build_search_agent(llm)`, `build_scrape_agent(llm)`, `build_writer_chain(llm)`, `build_critic_chain(llm)`
    - _Requirements: 1.4_

  - [ ]* 2.2 Write unit test for pipeline LLM threading
    - Mock `get_llm` and assert it is called exactly once per pipeline invocation
    - Assert the returned `llm` instance is passed to each builder

- [x] 3. Upgrade 1 — Add model configuration sidebar to `app.py`
  - Add a `with st.sidebar:` block containing `st.selectbox` for the five models and a password-masked `st.text_input` for the API key
  - Store the key in `st.session_state["user_api_key"]`; display a caption confirming it is session-only
  - Pass `model_name=selected_model` and `api_key=st.session_state.get("user_api_key")` to `run_research_pipeline()`
  - _Requirements: 1.1, 1.2_

- [x] 4. Checkpoint — Upgrade 1 complete
  - Ensure all tests pass, ask the user if questions arise.

- [x] 5. Upgrade 2 — Implement `pdf_generator.py`
  - [x] 5.1 Create `_ReportPDF` subclass with header and footer
    - Subclass `FPDF`; override `header()` to draw a top accent line, branding text, and truncated title
    - Override `footer()` to draw a bottom separator line and centred page number
    - Use only Helvetica (built-in); no external font files
    - _Requirements: 2.2_

  - [x] 5.2 Implement `generate_pdf()` public function
    - Accept `title`, `report_markdown`, `summary=""`, `references=None`
    - Call `_cover_block()` for the title card, `_section_heading()` + `_render_body()` for the report, and `_render_references()` for URLs
    - Extract URLs from `report_markdown` via `_extract_urls()` when `references` is `None`
    - Return `BytesIO` buffer contents as `bytes`
    - _Requirements: 2.2_

  - [x] 5.3 Implement Markdown-to-PDF body rendering in `_render_body()`
    - Dispatch `# / ## / ###` lines to bold headings (font sizes 13/12/11)
    - Dispatch `- / * / N.` lines to indented ASCII-dash list items
    - Add 3 mm spacing for blank lines
    - Strip `**bold**`, `*italic*`, `` `code` ``, `[text](url)` markers via `_strip_inline_md()`
    - _Requirements: 2.2_

  - [ ]* 5.4 Write unit tests for `generate_pdf()`
    - Assert the return value starts with `b"%PDF"`
    - Assert `_extract_urls()` returns all HTTPS URLs from a sample markdown string
    - Assert `_strip_inline_md()` removes all inline markers

- [x] 6. Upgrade 2 — Add PDF download button to `app.py`
  - In the Report tab, split into two columns (`dl_col`, `pdf_col`)
  - In `dl_col`, keep the existing Markdown download button unchanged
  - In `pdf_col`, call `generate_pdf(title=topic_label, report_markdown=result["final_report"])` and render `st.download_button`
  - Wrap in `try/except`; show `st.warning(f"PDF generation failed: {pdf_err}")` on error
  - _Requirements: 2.1_

- [x] 7. Checkpoint — Upgrade 2 complete
  - Ensure all tests pass, ask the user if questions arise.

- [x] 8. Upgrade 3 — Instrument `pipeline.py` for performance tracking
  - [x] 8.1 Add timing and token tracking per step
    - Record `pipeline_start = time.time()` before step 1
    - For each step, record `step_start` before the invoke call and compute `step_time = time.time() - step_start` after
    - Call `_extract_tokens(result)` for agent steps; use `(0, 0)` for chain steps
    - Append `{"name": ..., "time_sec": ..., "tokens_in": ..., "tokens_out": ...}` to `performance["steps"]`
    - _Requirements: 3.1, 3.2_

  - [x] 8.2 Implement `_extract_tokens()` helper
    - Read `result["messages"][-1].usage_metadata` from agent invoke results
    - Return `(input_tokens, output_tokens)` if present; return `(0, 0)` on any exception
    - _Requirements: 3.2_

  - [x] 8.3 Compute and attach totals to pipeline state
    - After all steps: set `performance["total_time_sec"]`
    - Compute `performance["total_tokens"]` as sum of all step `tokens_in + tokens_out`
    - Compute `performance["estimated_cost_usd"] = round(total_tokens / 1000 * 0.0001, 6)`
    - Assign `state["performance"] = performance` before returning
    - _Requirements: 3.1, 3.2_

  - [ ]* 8.4 Write unit tests for `_extract_tokens()` and cost calculation
    - Assert correct extraction from a mock `AIMessage` with `usage_metadata = {"input_tokens": 100, "output_tokens": 50}`
    - Assert `(0, 0)` is returned for a message without `usage_metadata`
    - Assert cost formula: `150 / 1000 * 0.0001 == 0.000015`

- [x] 9. Upgrade 3 — Add Performance tab to `app.py`
  - Add `perf_tab` to the `st.tabs()` call: `["Report", "Review", "Sources", "Performance"]`
  - In `perf_tab`, render three `st.metric` cards: total time, tokens tracked, estimated cost
  - Render a step breakdown using four `st.columns` (Step, Time (s), Tokens in, Tokens out)
  - Display `—` for token fields where the value is `0`
  - Add a `st.caption` explaining chain step token limitations
  - _Requirements: 3.3_

- [x] 10. Final checkpoint — All upgrades integrated
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for a faster implementation
- Each task references specific requirements for traceability
- Upgrades 1, 2, and 3 are independent; they can be implemented in any order
- The existing module-level `writer_chain` and `critic_chain` exports must be preserved throughout

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1.1"] },
    { "id": 1, "tasks": ["1.2", "1.3"] },
    { "id": 2, "tasks": ["2.1"] },
    { "id": 3, "tasks": ["2.2", "3"] },
    { "id": 4, "tasks": ["4"] },
    { "id": 5, "tasks": ["5.1", "8.1"] },
    { "id": 6, "tasks": ["5.2", "8.2"] },
    { "id": 7, "tasks": ["5.3", "8.3"] },
    { "id": 8, "tasks": ["5.4", "8.4"] },
    { "id": 9, "tasks": ["6", "9"] },
    { "id": 10, "tasks": ["7"] },
    { "id": 11, "tasks": ["10"] }
  ]
}
```
