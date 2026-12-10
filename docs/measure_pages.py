"""Record the physical page each heading lands on by hooking the renderer."""
import sys, re, json
sys.path.insert(0, "docs")
import render_docx as R

found = []
def hook(text, page):
    t = text.strip()
    if not t: return
    m = re.match(r'^(Chapter \d+)$', t)
    if m: found.append((t, page)); return
    m = re.match(r'^(\d{1,2}\.\d{1,2})\s\s+(.+)$', t)
    if m: found.append((f"{m.group(1)} {m.group(2)}", page)); return
    if re.match(r'^B\.\d$', t) or t.startswith("PART B"): found.append((t, page))
    if t in ("Applications","Conclusion and Future Prospects","References",
             "Publication Details","Appendix A","Appendix B","Appendix C"):
        found.append((t, page))

R.PAGE_HOOK = hook
R.render("deliverables/report/CivicEye_AI_Project_Report_BW.docx", "/tmp/_measure")
json.dump(found, open("/tmp/heading_pages.json","w"), indent=1)
print(f"{len(found)} headings recorded")
for t,p in found[:12]: print(f"  p{p:3d}  {t[:55]}")
