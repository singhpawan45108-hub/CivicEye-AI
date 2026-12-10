"""Iterate: render → measure heading pages → rewrite the TOC/LoF/LoT → rebuild,
until the measured pages stop changing. Makes the front matter self-correcting."""
import json, re, subprocess, sys
sys.path.insert(0, "docs")

DOCX = "deliverables/report/CivicEye_AI_Project_Report_BW.docx"
BUILD = "docs/build_report_bw.py"

def measure():
    import importlib, render_docx as R
    importlib.reload(R)
    heads, figs, tbls = [], [], []
    def hook(text, page):
        t = text.strip()
        m = re.match(r'^Chapter (\d+)$', t)
        if m: heads.append((f'CH{m.group(1)}', page)); return
        m = re.match(r'^(\d{1,2}\.\d{1,2})\s\s+(.+)$', t)
        if m: heads.append((f"{m.group(1)} {m.group(2)}", page)); return
        m = re.match(r'^Figure ([\d.]+):', t)
        if m: figs.append((m.group(1), page)); return
        m = re.match(r'^Table ([\d.]+):', t)
        if m: tbls.append((m.group(1), page)); return
        if re.match(r'^B\.\d$', t): heads.append((t, page)); return
        for key in ("Applications", "Conclusion and Future Prospects of the Project",
                    "References", "Publication Details", "Appendices",
                    "Project to Outcome Mapping", "PART B"):
            if t == key: heads.append((key, page)); return
    R.PAGE_HOOK = hook
    R.render(DOCX, "/tmp/_sync")
    off = [p for t,p in heads if t == 'CH1'][0] - 1
    return off, heads, figs, tbls

def rewrite(off, heads, figs, tbls):
    s = open(BUILD).read()
    real = {}
    for t, p in heads:
        real.setdefault(t, p - off)
    # ---- Contents
    i = s.index('    rows = [\n        ("", "Abstract"')
    j = s.index('\n    ]', i)
    blk = s[i:j]
    def fixrow(m):
        num, title, _pg = m.group(1), m.group(2), m.group(3)
        key = [k for k in real if k.startswith(num + ' ')]
        if num.startswith('CH'):
            key = [f"CH{num[2:]}"]
        if key and key[0] in real:
            return f'("{num}", "{title}", "{real[key[0]]}")'
        return m.group(0)
    # chapter rows carry numeric labels ("1".."10")
    def fixrow2(m):
        num, title, pg = m.group(1), m.group(2), m.group(3)
        cand = [f for f in real if re.match(rf'^{re.escape(num)}(\.\d+)?\s', f) or f == num]
        if num.isdigit() and f'CH{num}' in real:
            return f'("{num}", "{title}", "{real["CH"+num]}")'
        cand = [f for f in real if f.startswith(num + ' ')] if '.' in num else []
        if cand:
            return f'("{num}", "{title}", "{real[cand[0]]}")'
        return m.group(0)
    blk = re.sub(r'\("([\d.]+)", "([^"]+)", "(\d+)"\)', fixrow2, blk)
    # non-numbered rows
    for key in ("Applications", "References", "Publication Details",
                "Project to Outcome Mapping"):
        if key in real:
            blk = re.sub(rf'\("", "{re.escape(key)}", "\d+"\)',
                         f'("", "{key}", "{real[key]}")', blk)
    blk = re.sub(r'\("", "Conclusion and Future Prospects[^"]*", "\d+"\)',
                 f'("", "Conclusion and Future Prospects of the Project", "{real.get("Conclusion and Future Prospects of the Project", 0)}")', blk)
    s = s[:i] + blk + s[j:]

    # ---- List of Figures / Tables
    figp = {n: p - off for n, p in figs}
    tblp = {n: p - off for n, p in tbls}
    def fixlist(marker, table):
        nonlocal s
        i = s.index(marker)
        j = s.index('\n    ]', i)
        blk = s[i:j]
        def r(mm):
            num = mm.group(1)
            if num in table:
                return f'("{num}", "{mm.group(2)}"{mm.group(3)}, "{table[num]}")'
            return mm.group(0)
        s = s[:i] + re.sub(r'\("([\d.]+)", "([^"]*)"((?:\s*\+\s*[^,]*)?), "(\d+)"\)', r, blk) + s[j:]
    fixlist('    figs = [', figp)
    fixlist('    tbls = [', tblp)
    open(BUILD, 'w').write(s)

prev = None
for it in range(6):
    subprocess.run([sys.executable, BUILD], check=True, capture_output=True)
    off, heads, figs, tbls = measure()
    sig = tuple((t, p) for t, p in heads)
    if prev == sig:
        print(f"converged after {it} iterations (front matter = {off} pages)")
        break
    prev = sig
    rewrite(off, heads, figs, tbls)
    print(f"iter {it+1}: rewrote TOC/LoF/LoT")
else:
    print("did not fully converge")
