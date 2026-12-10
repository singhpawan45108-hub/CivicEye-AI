"""
Render a .docx to PNG pages without LibreOffice, by reading the OOXML directly.

This is a verification tool for the report generator: it honours paragraph
alignment, table borders/shading, image sizes and page borders closely enough
to catch layout defects.

    python3 docs/render_docx.py deliverables/report/CivicEye_AI_Project_Report_BW.docx /tmp/pages
"""
from __future__ import annotations

import base64
import io
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Emu
from PIL import Image, ImageDraw, ImageFont

DPI = 96
PX_PER_IN = DPI
EMU_PER_IN = 914400

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF = f"{FONT_DIR}/DejaVuSerif.ttf"
SERIF_BOLD = f"{FONT_DIR}/DejaVuSerif-Bold.ttf"
SERIF_IT = f"{FONT_DIR}/DejaVuSerif-Italic.ttf"
MONO = f"{FONT_DIR}/DejaVuSansMono.ttf"

_font_cache = {}


def font(size_pt, bold=False, italic=False, mono=False):
    key = (round(size_pt, 1), bold, italic, mono)
    if key in _font_cache:
        return _font_cache[key]
    px = max(5, int(size_pt * PX_PER_IN / 72))
    path = MONO if mono else (SERIF_BOLD if bold else (SERIF_IT if italic else SERIF))
    try:
        f = ImageFont.truetype(path, px)
    except Exception:
        f = ImageFont.load_default()
    _font_cache[key] = f
    return f


def emu2px(v):
    return int(v / EMU_PER_IN * PX_PER_IN)


def wrap(draw, text, fnt, max_w):
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip() if cur else w
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines or [""]


def para_props(p):
    """(size_pt, bold, italic, mono, align, space_after_pt, line_spacing)"""
    size, bold, italic, mono = 12.0, False, False, False
    for r in p.runs:
        if r.font.size:
            size = r.font.size.pt
        bold = bool(r.font.bold) or bold
        italic = bool(r.font.italic) or italic
        if r.font.name and "Courier" in r.font.name:
            mono = True
        break
    pf = p.paragraph_format
    align = p.alignment
    return (size, bold, italic, mono, align,
            pf.space_after.pt if pf.space_after else 0,
            pf.line_spacing or 1.5)


PAGE_HOOK = None   # fn(text, page_no)
BOTTOM_LIMIT = [10**9]   # folio-safe baseline, set by render()
NEW_PAGE_FN = [None]
TOP_MARGIN = [0]

def draw_paragraph(draw, p, x, y, width):
    text = p.text
    size, bold, italic, mono, align, sa, ls = para_props(p)
    has_img = "graphic" in p._p.xml
    if has_img:
        # pull the first inline image
        for run in p.runs:
            for blip in run._r.iter(
                    "{http://schemas.openxmlformats.org/drawingml/2006/main}blip"):
                rid = blip.get(
                    "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed")
                if not rid:
                    continue
                part = p.part.related_parts[rid]
                im = Image.open(io.BytesIO(part.blob)).convert("RGB")
                # inline shape extent
                ext = run._r.find(
                    ".//{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}extent")
                if ext is not None:
                    w = emu2px(int(ext.get("cx")))
                    h = emu2px(int(ext.get("cy")))
                else:
                    w, h = im.width, im.height
                im = im.resize((max(1, w), max(1, h)))
                px = x + (width - w) // 2 if align == WD_ALIGN_PARAGRAPH.CENTER else x
                if p.paragraph_format.keep_with_next and y + h + 30 > BOTTOM_LIMIT[0]:
                    if NEW_PAGE_FN[0]:
                        NEW_PAGE_FN[0]()
                        draw = CURRENT_DRAW[0]
                        y = TOP_MARGIN[0]
                draw._image.paste(im, (int(px), int(y)))
                return y + h + sa
        return y

    if not text.strip():
        return y + 8 + sa

    fnt = font(size, bold, italic, mono)
    lines = []
    for seg in str(text).split("\n"):
        lines.extend(wrap(draw, seg, fnt, width))
    lh = int(size * PX_PER_IN / 72 * (1.14 * ls))
    for ln in lines:
        if y + lh > BOTTOM_LIMIT[0]:
            break
        tw = draw.textlength(ln, font=fnt)
        if align == WD_ALIGN_PARAGRAPH.CENTER:
            lx = x + (width - tw) / 2
        elif align == WD_ALIGN_PARAGRAPH.RIGHT:
            lx = x + width - tw
        elif align == WD_ALIGN_PARAGRAPH.JUSTIFY and len(lines) > 1:
            lx = x
        else:
            lx = x
        draw.text((lx, y), ln, font=fnt, fill=(0, 0, 0))
        y += lh
    return y + sa * PX_PER_IN / 72


CURRENT_DRAW = [None]

def draw_table(draw, t, x, y, width, page_h=None, top=None, new_page=None):
    cols = len(t.columns)
    # per-cell tcW is authoritative (Word uses it); tblGrid is often left equal
    col_w = []
    for c in t.rows[0].cells:
        w = c.width
        col_w.append(emu2px(w) if w is not None else 0)
    if not col_w or sum(col_w) <= 0:
        col_w = [width // cols] * cols
    scale = width / sum(col_w)
    col_w = [w * scale for w in col_w]
    def cell_size(cell):
        for p_ in cell.paragraphs:
            for r_ in p_.runs:
                if r_.font.size: return r_.font.size.pt
        return 10.5

    for row in t.rows:
        cell_h = 0
        for ci, cell in enumerate(row.cells):
            sz = cell_size(cell)
            text = cell.text
            h = 0
            for line in text.split("\n"):
                n = max(1, len(wrap(draw, (line or " ").replace("\n", " "),
                                    font(sz), col_w[ci] - 8)))
                h += int(sz * PX_PER_IN / 72 * 1.3) * n
            cell_h = max(cell_h, h + 8)
        cell_h = max(cell_h, 20)
        # page break inside a long table
        if page_h and new_page and y + cell_h > page_h:
            new_page()
            draw = CURRENT_DRAW[0]          # new_page() swapped the image
            y = top
            cx = x
        cx = x
        for ci, cell in enumerate(row.cells):
            shaded = "D9D9D9" in cell._tc.xml
            if shaded:
                draw.rectangle([cx, y, cx + col_w[ci], y + cell_h], fill=(217, 217, 217))
            draw.rectangle([cx, y, cx + col_w[ci], y + cell_h], outline=(0, 0, 0))
            ty = y + 4
            sz = cell_size(cell)
            for line in cell.text.split("\n"):
                bold = any(r.font.bold for p in cell.paragraphs for r in p.runs)
                fnt = font(sz, bold=bold)
                for ln in wrap(draw, line or " ", fnt, col_w[ci] - 8):
                    draw.text((cx + 4, ty), ln, font=fnt, fill=(0, 0, 0))
                    ty += int(sz * PX_PER_IN / 72 * 1.3)
            cx += col_w[ci]
        y += cell_h
    return y + 8


def render(docx_path, outdir):
    doc = Document(docx_path)
    sec = doc.sections[0]
    W = emu2px(sec.page_width)
    H = emu2px(sec.page_height)
    ml = emu2px(sec.left_margin)
    mr = emu2px(sec.right_margin)
    mt = emu2px(sec.top_margin)
    mb = emu2px(sec.bottom_margin)
    content_w = W - ml - mr

    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    pages = []
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    y = mt
    page_no = 1
    border_inset = 14

    def new_page():
        nonlocal img, d, y, page_no
        # border
        d.rectangle([border_inset, border_inset, W - border_inset, H - border_inset],
                    outline=(0, 0, 0), width=2)
        # folio
        f = font(10)
        num = str(page_no)
        d.text(((W - d.textlength(num, font=f)) / 2, H - mb + 10), num, font=f, fill=(0, 0, 0))
        img.save(outdir / f"p{page_no:03d}.png")
        pages.append(page_no)
        page_no += 1
        img = Image.new("RGB", (W, H), "white")
        d = ImageDraw.Draw(img)
        d._image = img
        CURRENT_DRAW[0] = d
        y = mt

    d._image = img
    CURRENT_DRAW[0] = d
    BOTTOM_LIMIT[0] = H - mb - 4
    NEW_PAGE_FN[0] = new_page
    TOP_MARGIN[0] = mt

    body = doc.element.body
    for child in body.iterchildren():
        tag = child.tag.split("}")[-1]
        if tag == "p":
            from docx.text.paragraph import Paragraph
            p = Paragraph(child, doc)
            if PAGE_HOOK:
                PAGE_HOOK(p.text, page_no)
            if 'w:br w:type="page"' in child.xml or 'type="page"' in child.xml:
                new_page()
                continue
            need = 34
            # keep_together / widow control: measure the whole paragraph
            try:
                sz, _b, _i, _m, _a, _sa, _ls = para_props(p)
                _w = wrap(d, p.text or " ", font(sz), content_w)
                _h = len(_w) * int(sz * PX_PER_IN / 72 * (1.14 * _ls)) + 4
                if p.paragraph_format.keep_together:
                    need = max(need, _h)
            except Exception:
                pass
            if p.paragraph_format.keep_with_next:
                need = max(need, 110)   # title line + one line beneath
            if y + need > H - mb:
                new_page()
            y = draw_paragraph(d, p, ml, y, content_w)
        elif tag == "tbl":
            from docx.table import Table
            t = Table(child, doc)
            y = draw_table(d, t, ml, y, content_w, H - mb, mt, new_page)
    # flush last page
    d.rectangle([border_inset, border_inset, W - border_inset, H - border_inset],
                outline=(0, 0, 0), width=2)
    f = font(10)
    num = str(page_no)
    d.text(((W - d.textlength(num, font=f)) / 2, H - mb + 10), num, font=f, fill=(0, 0, 0))
    img.save(outdir / f"p{page_no:03d}.png")
    print(f"{page_no} pages → {outdir}")


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "/tmp/pages")
