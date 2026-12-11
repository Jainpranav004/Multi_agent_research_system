# -*- coding: utf-8 -*-
"""
pdf_generator.py
----------------
Generate a professionally formatted PDF research report using FPDF2.
"""

from __future__ import annotations

import re
from datetime import datetime
from io import BytesIO

from fpdf import FPDF


# ---------------------------------------------------------------------------
# Colour palette — matches the app's visual language
# ---------------------------------------------------------------------------
_INK_R, _INK_G, _INK_B = 23, 33, 43           # #17212B
_ACCENT_R, _ACCENT_G, _ACCENT_B = 49, 92, 140  # #315C8C
_MUTED_R, _MUTED_G, _MUTED_B = 100, 116, 139   # #64748B
_LINE_R, _LINE_G, _LINE_B = 226, 232, 240       # #E2E8F0
_PAPER_R, _PAPER_G, _PAPER_B = 245, 247, 250    # #F5F7FA


# ---------------------------------------------------------------------------
# Unicode → Latin-1 sanitiser
# ---------------------------------------------------------------------------

def _to_latin1(text: str) -> str:
    """
    Replace common Unicode characters with ASCII equivalents and encode
    anything remaining to Latin-1 (the only charset Helvetica supports).
    """
    _REPLACEMENTS = {
        "\u2013": "-",    # en-dash
        "\u2014": "-",    # em-dash
        "\u2018": "'",    # left single quotation mark
        "\u2019": "'",    # right single quotation mark / apostrophe
        "\u201C": '"',    # left double quotation mark
        "\u201D": '"',    # right double quotation mark
        "\u2026": "...",  # horizontal ellipsis
        "\u2192": "->",   # rightwards arrow
        "\u2190": "<-",   # leftwards arrow
        "\u2022": "-",    # bullet
        "\u00B7": "-",    # middle dot
        "\u00D7": "x",    # multiplication sign
        "\u2265": ">=",   # greater-than or equal to
        "\u2264": "<=",   # less-than or equal to
        "\u2260": "!=",   # not equal to
        "\u00A9": "(c)",  # copyright
        "\u00AE": "(R)",  # registered
        "\u2122": "(TM)", # trade mark
        "\u00A0": " ",    # non-breaking space
        "\u2011": "-",    # non-breaking hyphen
        "\u2012": "-",    # figure dash
        "\u2015": "-",    # horizontal bar
        "\u00BC": "1/4",  # vulgar fraction one quarter
        "\u00BD": "1/2",  # vulgar fraction one half
        "\u00BE": "3/4",  # vulgar fraction three quarters
        "\u2032": "'",    # prime
        "\u2033": "''",   # double prime
    }
    for char, replacement in _REPLACEMENTS.items():
        text = text.replace(char, replacement)
    # Any remaining characters outside Latin-1 become "?"
    return text.encode("latin-1", errors="replace").decode("latin-1")


class _ReportPDF(FPDF):
    """Custom FPDF subclass that adds a header and footer to every page."""

    def __init__(self, title: str):
        super().__init__(orientation="P", unit="mm", format="A4")
        self._report_title = _to_latin1(title)

    def header(self):
        # Thin accent line across the top
        self.set_draw_color(_ACCENT_R, _ACCENT_G, _ACCENT_B)
        self.set_line_width(0.6)
        self.line(10, 8, 200, 8)

        self.set_y(11)
        self.set_font("Helvetica", style="B", size=8)
        self.set_text_color(_ACCENT_R, _ACCENT_G, _ACCENT_B)
        # Left: "DEEP RESEARCH SYSTEM"
        self.cell(0, 5, "DEEP RESEARCH SYSTEM", align="L")
        # Right: short title (truncated to 60 chars)
        short = (self._report_title[:57] + "...") if len(self._report_title) > 60 else self._report_title
        self.set_x(10)
        self.set_text_color(_MUTED_R, _MUTED_G, _MUTED_B)
        self.cell(0, 5, short, align="R")
        self.ln(6)

    def footer(self):
        self.set_y(-13)
        self.set_draw_color(_LINE_R, _LINE_G, _LINE_B)
        self.set_line_width(0.4)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(1)
        self.set_font("Helvetica", size=8)
        self.set_text_color(_MUTED_R, _MUTED_G, _MUTED_B)
        # Page number centred
        self.cell(0, 5, f"Page {self.page_no()}", align="C")


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def generate_pdf(
    title: str,
    report_markdown: str,
    summary: str = "",
    references: list[str] | None = None,
) -> bytes:
    """
    Build a PDF from the research report and return it as bytes.

    Args:
        title:           Research topic / report title.
        report_markdown: Full report text (may contain Markdown-ish formatting).
        summary:         Optional short abstract shown on the first page.
        references:      Optional explicit list of reference URLs.
                         If None, references are extracted from report_markdown.

    Returns:
        Raw PDF bytes suitable for st.download_button(data=...).
    """
    if references is None:
        references = _extract_urls(report_markdown)

    pdf = _ReportPDF(title=title)
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.set_margins(left=18, top=18, right=18)
    pdf.add_page()

    # -----------------------------------------------------------------------
    # Cover block
    # -----------------------------------------------------------------------
    _cover_block(pdf, title, summary)

    # -----------------------------------------------------------------------
    # Report body
    # -----------------------------------------------------------------------
    _section_heading(pdf, "Research Report")
    _render_body(pdf, report_markdown)

    # -----------------------------------------------------------------------
    # References section
    # -----------------------------------------------------------------------
    if references:
        pdf.add_page()
        _section_heading(pdf, "References")
        _render_references(pdf, references)

    buf = BytesIO()
    pdf.output(buf)
    return buf.getvalue()


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _cover_block(pdf: _ReportPDF, title: str, summary: str) -> None:
    """Render the title card at the top of the first page."""
    pdf.set_fill_color(_PAPER_R, _PAPER_G, _PAPER_B)

    # Generation date badge
    date_str = datetime.now().strftime("%B %d, %Y")
    pdf.set_font("Helvetica", style="B", size=8)
    pdf.set_text_color(_ACCENT_R, _ACCENT_G, _ACCENT_B)
    pdf.cell(0, 6, date_str.upper(), align="L")
    pdf.ln(4)

    # Main title
    pdf.set_font("Helvetica", style="B", size=22)
    pdf.set_text_color(_INK_R, _INK_G, _INK_B)
    pdf.multi_cell(0, 10, _to_latin1(title))
    pdf.ln(3)

    # Divider
    pdf.set_draw_color(_ACCENT_R, _ACCENT_G, _ACCENT_B)
    pdf.set_line_width(0.8)
    pdf.line(18, pdf.get_y(), 100, pdf.get_y())
    pdf.ln(5)

    # Summary / abstract
    if summary:
        pdf.set_font("Helvetica", style="I", size=11)
        pdf.set_text_color(_MUTED_R, _MUTED_G, _MUTED_B)
        pdf.multi_cell(0, 6, _to_latin1(summary))
        pdf.ln(6)
    else:
        pdf.ln(4)


def _section_heading(pdf: FPDF, text: str) -> None:
    pdf.set_font("Helvetica", style="B", size=14)
    pdf.set_text_color(_ACCENT_R, _ACCENT_G, _ACCENT_B)
    pdf.cell(0, 8, _to_latin1(text))
    pdf.ln(2)
    pdf.set_draw_color(_LINE_R, _LINE_G, _LINE_B)
    pdf.set_line_width(0.3)
    pdf.line(18, pdf.get_y(), 192, pdf.get_y())
    pdf.ln(5)


def _render_body(pdf: FPDF, text: str) -> None:
    """
    Convert a Markdown-ish report to PDF paragraphs.

    Rules applied, in order:
    - Lines starting with # / ## / ### -> bold headings
    - Lines starting with * or - or a digit+dot -> list items
    - Blank lines -> paragraph break
    - Everything else -> normal body text
    """
    lines = text.splitlines()
    for raw_line in lines:
        line = raw_line.strip()

        if not line:
            pdf.ln(3)
            continue

        # --- Headings ---
        if line.startswith("### "):
            _subheading(pdf, line[4:], size=11)
        elif line.startswith("## "):
            _subheading(pdf, line[3:], size=12)
        elif line.startswith("# "):
            _subheading(pdf, line[2:], size=13)

        # --- List items ---
        elif re.match(r"^[-*]\s", line) or re.match(r"^\d+\.\s", line):
            content = re.sub(r"^[-*]\s|^\d+\.\s", "", line)
            content = _strip_inline_md(content)
            pdf.set_font("Helvetica", size=10)
            pdf.set_text_color(_INK_R, _INK_G, _INK_B)
            pdf.set_x(22)
            pdf.cell(5, 6, "-")
            pdf.set_x(27)
            pdf.multi_cell(165, 6, content)

        # --- Normal paragraph text ---
        else:
            content = _strip_inline_md(line)
            pdf.set_font("Helvetica", size=10)
            pdf.set_text_color(_INK_R, _INK_G, _INK_B)
            pdf.set_x(18)
            pdf.multi_cell(174, 6, content)


def _subheading(pdf: FPDF, text: str, size: int = 12) -> None:
    pdf.ln(2)
    pdf.set_font("Helvetica", style="B", size=size)
    pdf.set_text_color(_INK_R, _INK_G, _INK_B)
    pdf.set_x(18)
    pdf.multi_cell(174, 7, _strip_inline_md(text))
    pdf.ln(1)


def _render_references(pdf: FPDF, refs: list[str]) -> None:
    for i, url in enumerate(refs, start=1):
        pdf.set_font("Helvetica", size=9)
        pdf.set_text_color(_MUTED_R, _MUTED_G, _MUTED_B)
        pdf.set_x(18)
        label = f"[{i}]  "
        pdf.cell(10, 6, label)
        pdf.set_text_color(_ACCENT_R, _ACCENT_G, _ACCENT_B)
        pdf.multi_cell(164, 6, _to_latin1(url))
        pdf.ln(1)


def _strip_inline_md(text: str) -> str:
    """Remove **bold**, *italic*, `code` markers and sanitise to Latin-1."""
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"\*(.+?)\*", r"\1", text)
    text = re.sub(r"`(.+?)`", r"\1", text)
    text = re.sub(r"\[(.+?)\]\(.+?\)", r"\1", text)  # markdown links
    return _to_latin1(text)


def _extract_urls(text: str) -> list[str]:
    """Pull bare URLs from the report text for the references section."""
    pattern = r"https?://[^\s\)\]\>\"']+"
    found = re.findall(pattern, text)
    # Deduplicate while preserving order
    seen: set[str] = set()
    unique: list[str] = []
    for url in found:
        if url not in seen:
            seen.add(url)
            unique.append(url)
    return unique
