import os
import re
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from typing import Optional

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "generated_pdfs")


def _ensure_output_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def _draw_page_border(c: canvas.Canvas, width: float, height: float, margin_mm: float = 15):
    """
    Draw a thin border inset by margin_mm (in millimeters) from each edge.
    """
    margin = margin_mm * mm
    c.setLineWidth(0.8)
    c.rect(margin, margin, width - 2 * margin, height - 2 * margin, stroke=1, fill=0)


# -------------------------
# UPDATED FUNCTION HERE ✔
# -------------------------
def _strip_prompt_header(text: str) -> str:
    """
    Remove the prompt instructions header and any leading 'Rules:' block if present.
    - Removes blocks starting with '/* Prompt instructions used:' up to the next blank line.
    - Removes a 'Rules:' block up to the next 'Candidate Name:' or '### TASK_DOCUMENT' or '### QUESTIONS_DOCUMENT'.
    """
    if not text:
        return text

    cleaned = text

    # 1) Remove C-style header block like: /* Prompt instructions used: */ ... (up to first blank line)
    pattern_header = r"^\s*/\* Prompt instructions used: \*/.*?\n\s*\n"
    cleaned = re.sub(pattern_header, "", cleaned, flags=re.DOTALL | re.IGNORECASE)

    # 2) Remove a leading Rules: block
    pattern_rules = r"(?is)^\s*Rules:\s*.*?(?=(?:Candidate Name:|### TASK_DOCUMENT|### QUESTIONS_DOCUMENT|$))"
    cleaned = re.sub(pattern_rules, "", cleaned, count=1)

    # Trim leftover whitespace/newlines
    cleaned = cleaned.lstrip("\n\r\t ")

    return cleaned
# -------------------------
# END UPDATED FUNCTION
# -------------------------


def create_pdf(filename: str, text: str) -> str:
    """
    Creates a simple PDF with the provided text in the generated_pdfs/ folder.
    Strips any 'Prompt instructions used' header and draws a border on each page.
    Returns the full path to the created PDF.
    """
    _ensure_output_dir()

    if not filename.lower().endswith(".pdf"):
        filename = filename + ".pdf"
    full_path = os.path.join(OUTPUT_DIR, filename)

    # Clean text from prompt instructions and rules
    text = _strip_prompt_header(text)

    try:
        c = canvas.Canvas(full_path, pagesize=A4)
        width, height = A4
        margin = 20 * mm
        x = margin
        y = height - margin

        # Prepare text lines
        lines = text.splitlines()
        title = ""
        rest_lines = []

        if lines:
            for i, ln in enumerate(lines):
                if ln.strip():
                    title = ln.rstrip()
                    rest_lines = lines[i+1:]
                    break

        # Draw border on first page
        _draw_page_border(c, width, height, margin_mm=15)

        # Draw title
        if title:
            c.setFont("Helvetica-Bold", 14)
            c.drawString(x, y, title)
            y -= 18
        c.setFont("Helvetica", 10)

        remaining_text = "\n".join(rest_lines) if rest_lines else text

        from reportlab.lib.utils import simpleSplit

        wrapped = []
        usable_width = width - 2 * margin
        for para in remaining_text.split("\n"):
            if not para.strip():
                wrapped.append("")
            else:
                ws = simpleSplit(para, "Helvetica", 10, usable_width)
                wrapped.extend(ws)

        for line in wrapped:
            if y < margin + 12:
                c.showPage()
                _draw_page_border(c, width, height, margin_mm=15)
                y = height - margin
                c.setFont("Helvetica", 10)

            c.drawString(x, y, line)
            y -= 12

        c.save()
        return full_path

    except Exception as e:
        raise RuntimeError(f"Failed to create PDF: {e}")
