"""
Rough raster preview of a .pptx so layout defects are visible without
LibreOffice.  Draws rectangles, text (wrapped, approximated metrics) and
images, then writes one PNG per slide.

    python3 docs/render_pptx.py deliverables/ppt/CivicEye_Midterm.pptx /tmp/prev
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.util import Emu

EMU_PER_IN = 914400
SCALE = 110  # px per inch

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
FONT_REG = f"{FONT_DIR}/DejaVuSans.ttf"
FONT_BOLD = f"{FONT_DIR}/DejaVuSans-Bold.ttf"


def font_for(size_pt, bold=False):
    px = max(6, int(size_pt * SCALE / 72))
    try:
        return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, px)
    except Exception:
        return ImageFont.load_default()


def emu2px(v):
    return int(v / EMU_PER_IN * SCALE)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def render(path, outdir):
    prs = Presentation(path)
    W = emu2px(prs.slide_width)
    H = emu2px(prs.slide_height)
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    issues = []
    for idx, slide in enumerate(prs.slides, start=1):
        img = Image.new("RGB", (W, H), (255, 255, 255))
        d = ImageDraw.Draw(img)
        for sh in slide.shapes:
            x, y = emu2px(sh.left), emu2px(sh.top)
            w, h = emu2px(sh.width), emu2px(sh.height)
            if x < 0 or y < 0 or x + w > W + 2 or y + h > H + 2:
                issues.append((idx, "OUT-OF-BOUNDS", sh.shape_type, x, y, w, h))
            # fill
            try:
                if sh.fill.type is not None and sh.fill.type == 1:
                    c = sh.fill.fore_color.rgb
                    col = (c[0], c[1], c[2])
                    if sh.shape_type == 1 or "ROUND" in str(sh.shape_type):
                        d.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=col)
                    else:
                        d.rectangle([x, y, x + w, y + h], fill=col)
            except Exception:
                pass
            if sh.shape_type == 13:  # picture
                try:
                    import io
                    blob = sh.image.blob
                    im = Image.open(io.BytesIO(blob)).convert("RGB")
                    im = im.resize((max(1, w), max(1, h)))
                    img.paste(im, (x, y))
                except Exception as e:
                    d.rectangle([x, y, x + w, y + h], outline=(200, 0, 0), width=2)
                    issues.append((idx, "IMG-FAIL", str(e)[:60], x, y, w, h))
                continue
            if sh.has_table:
                tbl = sh.table
                col_w = [emu2px(c.width) for c in tbl.columns]
                cy = y
                for i, row in enumerate(tbl.rows):
                    rh = max(emu2px(row.height), 14)
                    cx = x
                    for j, cell in enumerate(row.cells):
                        cw = col_w[j] if j < len(col_w) else 60
                        try:
                            ccol = cell.fill.fore_color.rgb if cell.fill.type == 1 else None
                            fill = (ccol[0], ccol[1], ccol[2]) if ccol else None
                        except Exception:
                            fill = None
                        d.rectangle([cx, cy, cx + cw, cy + rh], fill=fill, outline=(140, 140, 140))
                        txt = cell.text.strip()
                        if txt:
                            runs = [r for p_ in cell.text_frame.paragraphs for r in p_.runs]
                            size = runs[0].font.size.pt if runs and runs[0].font.size else 11
                            bold = bool(runs[0].font.bold) if runs else False
                            fnt = font_for(size, bold)
                            tcol = (20, 20, 20)
                            maxw = max(10, cw - 8)
                            lines = wrap(d, txt, fnt, maxw)
                            ty = cy + max(2, (rh - len(lines) * int(size * SCALE / 72 * 1.2)) // 2)
                            for ln in lines:
                                d.text((cx + 4, ty), ln, font=fnt, fill=tcol)
                                ty += int(size * SCALE / 72 * 1.2)
                        cx += cw
                    cy += rh
                if cy > y + h + 6:
                    issues.append((idx, "TABLE-OVERFLOW", f"need {cy-y}px have {h}px", x, y, w, h))
                continue
            if sh.has_text_frame and sh.text_frame.text.strip():
                cy = y
                for p in sh.text_frame.paragraphs:
                    txt = "".join(r.text for r in p.runs)
                    if not txt:
                        cy += 6
                        continue
                    r0 = p.runs[0]
                    size = r0.font.size.pt if r0.font.size else 18
                    bold = bool(r0.font.bold)
                    fnt = font_for(size, bold)
                    try:
                        col = r0.font.color.rgb
                        tcol = (col[0], col[1], col[2])
                    except Exception:
                        tcol = (30, 30, 30)
                    lines = wrap(d, txt, fnt, max(10, w))
                    lh = int(size * SCALE / 72 * 1.28)
                    for ln in lines:
                        d.text((x, cy), ln, font=fnt, fill=tcol)
                        cy += lh
                    cy += int(p.space_after.pt * SCALE / 72) if p.space_after else 0
                if cy > y + h + 14:
                    issues.append((idx, "TEXT-OVERFLOW",
                                   f"need {cy-y}px have {h}px",
                                   x, y, w, h))
        img.save(outdir / f"slide{idx:02d}.png")
    print(f"{len(prs.slides.__iter__.__self__._sldIdLst)} slides → {outdir}")
    if issues:
        print("layout issues:")
        for i in issues:
            print("  ", i)
    else:
        print("no gross layout issues detected")


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "/tmp/prev")
