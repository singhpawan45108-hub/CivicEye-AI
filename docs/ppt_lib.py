"""
Build the mid-term and end-term presentation decks (.pptx).

    python3 docs/build_ppt.py

Design: 16:9, dark "command centre" theme matching the application UI, with
speaker notes on every slide.  Figures/screenshots are placed at their true
aspect ratio so nothing is distorted.
"""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments"
FIG = EXP / "figures"
DIA = ROOT / "deliverables" / "diagrams"
SHOT = ROOT / "deliverables" / "screenshots"
OUT = ROOT / "deliverables" / "ppt"
OUT.mkdir(parents=True, exist_ok=True)

CM = json.loads((EXP / "classification_metrics.json").read_text())
DM = json.loads((EXP / "dedup_metrics.json").read_text())
LM = json.loads((EXP / "latency_metrics.json").read_text())
PA = json.loads((EXP / "prompt_ablation.json").read_text())

# ── palette ─────────────────────────────────────────────────────────────
BG = RGBColor(0xFF, 0xFF, 0xFF)
PANEL = RGBColor(0xF2, 0xF2, 0xF2)
PANEL2 = RGBColor(0xBF, 0xBF, 0xBF)
INK = RGBColor(0x00, 0x00, 0x00)
MUTED = RGBColor(0x59, 0x59, 0x59)
ACCENT = RGBColor(0x00, 0x00, 0x00)
TEAL = RGBColor(0x00, 0x00, 0x00)
AMBER = RGBColor(0x40, 0x40, 0x40)
ROSE = RGBColor(0x40, 0x40, 0x40)
WHITE = RGBColor(0x00, 0x00, 0x00)

W, H = Inches(13.333), Inches(7.5)


# ── primitives ──────────────────────────────────────────────────────────
def blank(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, H)
    bg.fill.solid(); bg.fill.fore_color.rgb = BG
    bg.line.fill.background(); bg.shadow.inherit = False
    return s


def txbox(slide, x, y, w, h, text, size=18, bold=False, color=INK,
          align=PP_ALIGN.LEFT, font="Times New Roman", line=1.15, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    for i, line_txt in enumerate(str(text).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line
        r = p.add_run(); r.text = line_txt
        r.font.size = Pt(size); r.font.bold = bold
        r.font.color.rgb = color; r.font.name = font
    return tb


def bullets(slide, x, y, w, h, items, size=16, color=INK, space=10,
            bullet_color=ACCENT):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space)
        p.line_spacing = 1.22
        lead = "▪  " if not str(it).startswith(("→", "–")) else ""
        if isinstance(it, tuple):
            head, rest = it
            r = p.add_run(); r.text = "▪  "
            r.font.size = Pt(size); r.font.color.rgb = bullet_color
            r.font.name = "Times New Roman"
            r = p.add_run(); r.text = head + "  "
            r.font.size = Pt(size); r.font.bold = True
            r.font.color.rgb = WHITE; r.font.name = "Times New Roman"
            r = p.add_run(); r.text = rest
            r.font.size = Pt(size); r.font.color.rgb = color
            r.font.name = "Times New Roman"
        else:
            r = p.add_run(); r.text = lead + str(it)
            r.font.size = Pt(size); r.font.color.rgb = color
            r.font.name = "Times New Roman"
    return tb


def card(slide, x, y, w, h, fill=PANEL, line=None, radius=0.035):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    sh.adjustments[0] = radius
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line:
        sh.line.color.rgb = line; sh.line.width = Pt(1)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def accent_bar(slide, x, y, w=Inches(0.9), h=Inches(0.07), color=ACCENT):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    sh.adjustments[0] = 0.5
    sh.fill.solid(); sh.fill.fore_color.rgb = color
    sh.line.fill.background(); sh.shadow.inherit = False
    return sh


def header(slide, kicker, title, num):
    accent_bar(slide, Inches(0.9), Inches(0.5), Inches(0.7), Inches(0.06), ACCENT)
    txbox(slide, Inches(0.9), Inches(0.66), Inches(10.5), Inches(0.3),
          kicker.upper(), size=11, bold=True, color=ACCENT)
    txbox(slide, Inches(0.9), Inches(0.95), Inches(11.3), Inches(1.0),
          title, size=27, bold=True, color=WHITE, line=1.1)
    txbox(slide, Inches(12.1), Inches(0.62), Inches(0.6), Inches(0.3),
          f"{num:02d}", size=13, bold=True, color=PANEL2, align=PP_ALIGN.RIGHT)


def footer(slide, text):
    # Sits above the presenter strip (which owns the bottom rail at 6.92 in).
    txbox(slide, Inches(0.9), Inches(6.58), Inches(11.6), Inches(0.28),
          text, size=9, color=RGBColor(0x59, 0x59, 0x59))


def pic(slide, path, x, y, max_w, max_h, border=True):
    """Place an image at its true aspect ratio inside the given box."""
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(max_w / iw, max_h / ih)
    w, h = int(iw * scale), int(ih * scale)
    px = int(x + (max_w - w) / 2)
    py = int(y + (max_h - h) / 2)
    if border:
        bg = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                    px - Emu(6000), py - Emu(6000),
                                    w + Emu(12000), h + Emu(12000))
        bg.adjustments[0] = 0.03
        bg.fill.solid(); bg.fill.fore_color.rgb = WHITE
        bg.line.fill.background(); bg.shadow.inherit = False
    return slide.shapes.add_picture(str(path), px, py, w, h)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def kpi(slide, x, y, w, h, value, label, color=TEAL, sub=None):
    """Metric tile: value, label, and an optional sub-line on its own row.

    The label box is capped at 0.3 in and the sub-line starts at 1.16 in so a
    two-line label (e.g. 'accuracy on auto-accepted') can never overlap it.
    """
    card(slide, x, y, w, h, PANEL)
    txbox(slide, x + Inches(0.22), y + Inches(0.14), w - Inches(0.44), Inches(0.58),
          value, size=28, bold=True, color=color)
    txbox(slide, x + Inches(0.22), y + Inches(0.74), w - Inches(0.44), Inches(0.34),
          label, size=10.5, color=MUTED)
    if sub:
        txbox(slide, x + Inches(0.22), y + Inches(1.16), w - Inches(0.44), Inches(0.3),
              sub, size=8.5, color=RGBColor(0x59, 0x59, 0x59))


def table(slide, x, y, w, rows, col_w=None, header_fill=PANEL2, size=11,
          row_h=Inches(0.38)):
    nrows, ncols = len(rows), len(rows[0])
    shape = slide.shapes.add_table(nrows, ncols, x, y, w, row_h * nrows)
    tbl = shape.table
    if col_w:
        total = sum(col_w)
        for j, cw in enumerate(col_w):
            tbl.columns[j].width = Emu(int(w * cw / total))
    for i, row in enumerate(rows):
        tbl.rows[i].height = row_h
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.text = ""
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.margin_top = cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = header_fill if i == 0 else (
                PANEL if i % 2 else BG)
            p = cell.text_frame.paragraphs[0]
            r = p.add_run(); r.text = str(val)
            r.font.size = Pt(size)
            r.font.bold = (i == 0)
            r.font.name = "Times New Roman"
            r.font.color.rgb = ACCENT if i == 0 else INK
    return tbl
