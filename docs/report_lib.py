"""
Generate the full B.Tech Capstone Project Report as an editable DOCX.

    python3 docs/build_report.py

Reads live metrics from ../experiments/*.json so the report cannot drift from
the measured results.  Output: deliverables/report/CivicEye_AI_Project_Report.docx
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Cm, RGBColor, Inches

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments"
FIG = EXP / "figures"
DIA = ROOT / "deliverables" / "diagrams"
SHOT = ROOT / "deliverables" / "screenshots"
OUT = ROOT / "deliverables" / "report"
OUT.mkdir(parents=True, exist_ok=True)

NAVY = RGBColor(0x14, 0x1B, 0x3D)
ACCENT = RGBColor(0x4F, 0x46, 0xE5)
GREY = RGBColor(0x64, 0x74, 0x8B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEAL = RGBColor(0x0D, 0x94, 0x88)

PROJECT = ("CivicEye AI: An AI-Powered Smart Civic Issue Detection "
           "and Management System")
GUIDE = "Dr. Vitthal Sadashiv Gutte"
DEPT = "Department of Computer Engineering and Technology"
UNIV = "Dr. Vishwanath Karad MIT World Peace University, Pune"
AY = "2026 – 2027"

STUDENTS = [
    ("Mazin Ansari", "1032221387"),
    ("Pawan Kumar Singh", "1032221402"),
    ("Ayush Mahajan", "1032221418"),
    ("Chaitanya Purkar", "1032221431"),
]

# ── live metrics ─────────────────────────────────────────────────────────
CM = json.loads((EXP / "classification_metrics.json").read_text())
DM = json.loads((EXP / "dedup_metrics.json").read_text())
LM = json.loads((EXP / "latency_metrics.json").read_text())
PA = json.loads((EXP / "prompt_ablation.json").read_text())
PI = json.loads((EXP / "priority_invariants.json").read_text())


def pct(x):
    return f"{100 * x:.1f}%"


def dec(x, n=3):
    return f"{x:.{n}f}"


# ── docx helpers ─────────────────────────────────────────────────────────
def shade(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def cell_text(cell, text, size=9, bold=False, color=None,
              align=None, italic=False):
    cell.text = ""
    p = cell.paragraphs[0]
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    _runs(p, text, size, base_bold=bold, base_italic=italic, color=color)


def r_(t, i):
    """Row accessor that grows the table on demand.

    Declaring the exact row count in a literal is error-prone as content is
    edited; growing lazily keeps every generator loop safe.
    """
    while len(t.rows) <= i:
        t.add_row()
    return t.rows[i]


def add_table(doc, rows, cols, widths=None, style="Table Grid"):
    t = doc.add_table(rows=rows, cols=cols)
    t.style = style
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    if widths:
        for r in t.rows:
            for i, w in enumerate(widths):
                r.cells[i].width = Cm(w)
    return t


def h1(doc, text, num=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.keep_with_next = True
    r = p.add_run((f"{num}  " if num else "") + text)
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = NAVY
    r.font.name = "Calibri"
    # bottom rule
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "12")
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), "4F46E5")
    pbdr.append(bottom)
    pPr.append(pbdr)
    return p


def h2(doc, text, num=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run((f"{num}  " if num else "") + text)
    r.font.size = Pt(12.5)
    r.font.bold = True
    r.font.color.rgb = ACCENT
    r.font.name = "Calibri"
    return p


def h3(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.size = Pt(10.5)
    r.font.bold = True
    r.font.color.rgb = NAVY
    r.font.name = "Calibri"
    return p


_INLINE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|(?<![*\w])\*[^*\n]+\*(?![*\w]))")


def _runs(p, text, size, base_bold=False, base_italic=False, color=None):
    """Render **bold**, *italic* and `code` spans into a paragraph."""
    text = str(text).replace("\u2014\u2014", "\u2014")
    for part in _INLINE.split(text):
        if not part:
            continue
        bold, italic, mono = base_bold, base_italic, False
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            part, bold = part[2:-2], True
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            part, mono = part[1:-1], True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, italic = part[1:-1], True
        run = p.add_run(part)
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.name = "Consolas" if mono else "Calibri"
        if mono:
            run.font.size = Pt(size - 0.8)
        if color is not None:
            run.font.color.rgb = color


def para(doc, text, size=10.5, justify=True, space_after=8, italic=False,
         color=None, first_indent=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if justify else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.4
    if first_indent:
        p.paragraph_format.first_line_indent = Cm(first_indent)
    _runs(p, text, size, base_italic=italic, color=color)
    return p


def bullets(doc, items, size=10.3, style="List Bullet"):
    for it in items:
        p = doc.add_paragraph(style=style)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.25
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        _runs(p, it, size)


def figure(doc, path, caption, width_in=6.2):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Inches(width_in))
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_after = Pt(12)
    r = c.add_run(caption)
    r.font.size = Pt(8.8)
    r.font.italic = True
    r.font.color.rgb = GREY
    r.font.name = "Calibri"


def table_caption(doc, caption):
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_before = Pt(8)
    c.paragraph_format.space_after = Pt(3)
    c.paragraph_format.keep_with_next = True
    r = c.add_run(caption)
    r.font.size = Pt(8.8)
    r.font.italic = True
    r.font.color.rgb = GREY
    r.font.name = "Calibri"


def page_break(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def header_row(t, labels, size=8.8):
    for j, h in enumerate(labels):
        shade(t.rows[0].cells[j], "141B3D")
        cell_text(t.rows[0].cells[j], h, size=size, bold=True, color=WHITE,
                  align=WD_ALIGN_PARAGRAPH.CENTER)


def set_footer(section, text):
    f = section.footer
    p = f.paragraphs[0]
    p.text = ""
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.font.size = Pt(8)
    r.font.color.rgb = GREY
    r.font.name = "Calibri"


def add_page_numbers(section):
    """PAGE field in the footer's right slot."""
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "1"
    r.append(t)
    fld.append(r)
    run._r.addnext(fld)
