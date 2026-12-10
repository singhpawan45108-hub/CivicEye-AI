"""
Formatting primitives for the MIT-WPU official black-and-white project report.

Matches the university template exactly:
  • Times New Roman body, 12 pt, 1.5 line spacing, justified
  • Page border on every page (thin double rule)
  • Roman numeral folios for front matter, Arabic for the body
  • Chapter divider pages with centred "Chapter N / Title"
  • Tables: grey header row, black grid, bold "Table N.M: caption" ABOVE
  • Figures: centred image, "Figure N.M: caption" BELOW
  • No colour anywhere — black, white and grey only
"""
from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Cm, Inches, RGBColor, Emu

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "deliverables" / "report" / "assets"
FIG_BW = ASSETS / "fig_bw"
DIA_BW = ASSETS / "dia_bw"
SHOT_BW = ASSETS / "shot_bw"

BLACK = RGBColor(0x00, 0x00, 0x00)
GREY_HDR = "D9D9D9"     # table header fill
GREY_LIGHT = "F2F2F2"

BODY_FONT = "Times New Roman"
BODY_PT = 12
CAPTION_PT = 10.5


# ───────────────────────────── page setup ────────────────────────────────
def _el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn(f"w:{k}"), str(v))
    return e


def add_page_border(section, sz=8, space=24):
    """Thin single-rule border around every page, as in the template."""
    sectPr = section._sectPr
    for old in sectPr.findall(qn("w:pgBorders")):
        sectPr.remove(old)
    pg = OxmlElement("w:pgBorders")
    pg.set(qn("w:offsetFrom"), "page")
    for edge in ("top", "left", "bottom", "right"):
        b = OxmlElement(f"w:{edge}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), str(sz))
        b.set(qn("w:space"), str(space))
        b.set(qn("w:color"), "000000")
        pg.append(b)
    sectPr.append(pg)


def set_folio(section, fmt="decimal", start=None):
    """Set page-number format (decimal | upperRoman | lowerRoman)."""
    sectPr = section._sectPr
    for old in sectPr.findall(qn("w:pgNumType")):
        sectPr.remove(old)
    pg = OxmlElement("w:pgNumType")
    pg.set(qn("w:fmt"), fmt)
    if start is not None:
        pg.set(qn("w:start"), str(start))
    sectPr.append(pg)


def add_footer_folio(section, font_size=10):
    """Centred page number in the footer, no other ornament."""
    section.footer.is_linked_to_previous = False
    p = section.footer.paragraphs[0]
    p.text = ""
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.font.name = BODY_FONT
    run.font.size = Pt(font_size)
    run.font.color.rgb = BLACK
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rF = OxmlElement("w:rFonts")
    rF.set(qn("w:ascii"), BODY_FONT)
    rF.set(qn("w:hAnsi"), BODY_FONT)
    rPr.append(rF)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(font_size * 2)))
    rPr.append(sz)
    r.append(rPr)
    t = OxmlElement("w:t")
    t.text = "1"
    r.append(t)
    fld.append(r)
    run._r.addnext(fld)


def add_header_text(section, text, font_size=9):
    section.header.is_linked_to_previous = False
    p = section.header.paragraphs[0]
    p.text = ""
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run(text)
    r.font.name = BODY_FONT
    r.font.size = Pt(font_size)
    r.font.color.rgb = BLACK
    # bottom rule under the header
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "2")
    bottom.set(qn("w:color"), "000000")
    pbdr.append(bottom)
    pPr.append(pbdr)


def setup_section(section, *, folio_fmt="decimal", start=None,
                  border=True, header=None):
    """A4, template margins, border, folio."""
    section.page_height = Cm(29.7)
    section.page_width = Cm(21.0)
    section.top_margin = Cm(2.4)
    section.bottom_margin = Cm(2.2)
    section.left_margin = Cm(2.8)
    section.right_margin = Cm(2.2)
    section.header_distance = Cm(1.1)
    section.footer_distance = Cm(1.1)
    if border:
        add_page_border(section)
    set_folio(section, folio_fmt, start)
    add_footer_folio(section)
    if header:
        add_header_text(section, header)
    return section


# ───────────────────────────── text helpers ──────────────────────────────
_INLINE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|(?<![*\w])\*[^*\n]+\*(?![*\w]))")


def _runs(p, text, size=BODY_PT, bold=False, italic=False, color=BLACK,
          font=BODY_FONT):
    for part in _INLINE.split(str(text)):
        if not part:
            continue
        b, i, mono = bold, italic, False
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            part, b = part[2:-2], True
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            part, mono = part[1:-1], True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, i = part[1:-1], True
        run = p.add_run(part)
        run.font.size = Pt(size - 1 if mono else size)
        run.font.bold = b
        run.font.italic = i
        run.font.name = "Courier New" if mono else font
        run.font.color.rgb = color


def body(doc, text, size=BODY_PT, space_after=10, indent_first=0.0,
         line_spacing=1.5, justify=True, bold=False, italic=False,
         keep_together=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if justify else WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_after = Pt(space_after)
    if keep_together:
        pf.keep_together = True
    pf.line_spacing = line_spacing
    if indent_first:
        pf.first_line_indent = Cm(indent_first)
    _runs(p, text, size=size, bold=bold, italic=italic)
    return p


def body_compact(doc, text, size=11, space_after=9, line_spacing=1.3):
    """Body paragraph at abstract density: 11 pt, 1.3 spacing."""
    return body(doc, text, size=size, space_after=space_after,
                line_spacing=line_spacing)


def numbered(doc, text, size=BODY_PT):
    p = doc.add_paragraph(style="List Number")
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.4
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    _runs(p, text, size=size)
    return p


def bullet(doc, text, size=BODY_PT):
    """Bullet rendered as '•' + tab (matches the template's look)."""
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(1.0)
    p.paragraph_format.first_line_indent = Cm(-0.5)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.4
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run("\u2022  ")
    r.font.size = Pt(size)
    r.font.name = BODY_FONT
    _runs(p, text, size=size)
    return p


# ─────────────────────────── headings ────────────────────────────────────
def h_chapter(doc, num, title):
    """Chapter divider page: centred 'Chapter N' / title, template style."""
    for _ in range(7):
        sp = doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(0)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(f"Chapter {num}")
    r.font.name = BODY_FONT
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = BLACK

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(title)
    r.font.name = BODY_FONT
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = BLACK
    page_break(doc)


def h1(doc, text, bare=False):
    """Section heading inside a chapter (e.g. 5.3 High-level architecture)."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14 if not bare else 0)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(text)
    r.font.name = BODY_FONT
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = BLACK
    return p


def h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = BODY_FONT
    r.font.size = Pt(12.5)
    r.font.bold = True
    r.font.color.rgb = BLACK
    return p


def h3(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = BODY_FONT
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.italic = True
    r.font.color.rgb = BLACK
    return p


def page_break(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.add_run().add_break(WD_BREAK.PAGE)


# ──────────────────────────── tables ─────────────────────────────────────
def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def cell(c, text, size=10.5, bold=False, align=None, italic=False):
    c.text = ""
    p = c.paragraphs[0]
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.0
    _runs(p, text, size=size, bold=bold, italic=italic)
    c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER


def row(t, i):
    while len(t.rows) <= i:
        t.add_row()
    return t.rows[i]


def table_caption(doc, text):
    """Bold caption ABOVE the table, exactly as the template does it."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = BODY_FONT
    r.font.size = Pt(CAPTION_PT)
    r.font.bold = True
    r.font.color.rgb = BLACK
    return p


def figure_caption(doc, text):
    """Caption BELOW the figure, template style."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(12)
    r = p.add_run(text)
    r.font.name = BODY_FONT
    r.font.size = Pt(CAPTION_PT)
    r.font.color.rgb = BLACK
    return p


def make_table(doc, nrows, cols, widths_cm=None, header=True):
    t = doc.add_table(rows=nrows, cols=cols)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    if widths_cm:
        for r in t.rows:
            for j, w in enumerate(widths_cm):
                if j < len(r.cells):
                    r.cells[j].width = Cm(w)
        # keep tblGrid in step with the cells, otherwise Word and Google Docs
        # fall back to equal columns
        from docx.shared import Cm as _Cm
        grid = t._tbl.tblGrid
        for gc, w in zip(grid.gridCol_lst, widths_cm):
            gc.w = _Cm(w)
        # Word ignores tcW unless the table layout is fixed and tblW is explicit
        tblPr = t._tbl.tblPr
        for tag in ("w:tblLayout", "w:tblW"):
            for el in tblPr.findall(qn(tag)):
                tblPr.remove(el)
        layout = OxmlElement("w:tblLayout")
        layout.set(qn("w:type"), "fixed")
        tblPr.append(layout)
        tw = OxmlElement("w:tblW")
        tw.set(qn("w:type"), "dxa")
        tw.set(qn("w:w"), str(int(sum(widths_cm) * 567)))   # cm → twips
        tblPr.append(tw)
    if header:
        for j in range(cols):
            shade(t.rows[0].cells[j], GREY_HDR)
        # repeat the header row when the table breaks across pages
        trPr = t.rows[0]._tr.get_or_add_trPr()
        hdr = OxmlElement("w:tblHeader")
        hdr.set(qn("w:val"), "true")
        trPr.append(hdr)
    # allow rows to break across pages (a long Contents table must flow)
    for r in t.rows:
        trPr = r._tr.get_or_add_trPr()
        if trPr.find(qn("w:cantSplit")) is None:
            cant = OxmlElement("w:cantSplit")
            cant.set(qn("w:val"), "false")
            trPr.append(cant)
    return t


def data_table(doc, caption, headers, rows, widths_cm=None, size=10.5,
               aligns=None, highlight_last=False):
    """Caption + header + body rows, with the template's grey header band."""
    if caption:
        table_caption(doc, caption)
    t = make_table(doc, max(len(rows) + 1, 2), len(headers), widths_cm)
    for j, h in enumerate(headers):
        cell(t.rows[0].cells[j], h, size=size, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER)
    for i, r in enumerate(rows, start=1):
        for j, v in enumerate(r):
            al = None
            if aligns and j < len(aligns) and aligns[j] == "c":
                al = WD_ALIGN_PARAGRAPH.CENTER
            cell(row(t, i).cells[j], v, size=size, bold=(highlight_last and i == len(rows)),
                 align=al)
    doc.add_paragraph().paragraph_format.space_after = Pt(6)
    return t


# ──────────────────────────── figures ────────────────────────────────────
def figure(doc, path, caption, width_in=5.6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Inches(width_in))
    if caption:
        figure_caption(doc, caption)


def code_block(doc, text, size=9):
    t = doc.add_table(rows=1, cols=1)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.rows[0].cells[0]
    c.text = ""
    p = c.paragraphs[0]
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    r.font.name = "Courier New"
    r.font.size = Pt(size)
    r.font.color.rgb = BLACK
    doc.add_paragraph().paragraph_format.space_after = Pt(6)


def shaded_quote(doc, text, bold=False, size=11.5):
    """A bordered, lightly shaded paragraph used for statements of intent
    and for the accuracy-contract strip. Paragraph shading is used instead of
    a one-cell table so that the text can flow across lines without clipping."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.left_indent = Cm(0.4)
    pf.right_indent = Cm(0.4)
    pf.space_before = Pt(8)
    pf.space_after = Pt(12)
    pf.line_spacing = 1.4
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), "F2F2F2")
    pPr.append(shd)
    bdr = OxmlElement("w:pBdr")
    for edge in ("top", "left", "bottom", "right"):
        b = OxmlElement(f"w:{edge}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), "6")
        b.set(qn("w:space"), "6")
        b.set(qn("w:color"), "000000")
        bdr.append(b)
    pPr.append(bdr)
    _runs(p, text, size=size, bold=bold, italic=not bold)
    return p


def h_divider(doc, title):
    """A standalone section title on its own page, vertically placed like the
    chapter dividers in the template (no 'Chapter N' line)."""
    for _ in range(7):
        sp = doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(0)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(14)
    r = p.add_run(title)
    r.font.name = BODY_FONT
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = BLACK
    return p
