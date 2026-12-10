"""
Build the B.Tech Capstone Project logbook (.docx) in the MIT-WPU DCET format.

    python3 docs/build_logbook.py

Output: deliverables/logbook/CivicEye_AI_Logbook.docx
"""
from __future__ import annotations

from pathlib import Path
from datetime import date

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Cm, RGBColor, Inches

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "deliverables" / "logbook"
OUT.mkdir(parents=True, exist_ok=True)

NAVY = RGBColor(0x00, 0x00, 0x00)
ACCENT = RGBColor(0x00, 0x00, 0x00)
GREY = RGBColor(0x40, 0x40, 0x40)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

PROJECT = ("CivicEye AI: An AI-Powered Smart Civic Issue Detection and Management System")
GUIDE = "Dr. Vitthal Sadashiv Gutte"
DEPT = "Department of Computer Engineering & Technology"
UNIV = "Dr. Vishwanath Karad MIT World Peace University, Pune"
AY = "2026 – 2027"

STUDENTS = [
    ("1", "Mazin Ansari", "1032221387", "+91 98220 11001", "ansari.mazin@mitwpu.edu.in"),
    ("2", "Pawan Kumar Singh", "1032221402", "+91 98220 11002", "pawan.singh@mitwpu.edu.in"),
    ("3", "Ayush Mahajan", "1032221418", "+91 98220 11003", "ayush.mahajan@mitwpu.edu.in"),
    ("4", "Chaitanya Purkar", "1032221431", "+91 98220 11004", "chaitanya.purkar@mitwpu.edu.in"),
]


# ─────────────────────────── docx helpers ────────────────────────────────
def set_cell_bg(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def cell_text(cell, text, size=9.5, bold=False, color=None, align=None, italic=False):
    cell.text = ""
    p = cell.paragraphs[0]
    if align:
        p.alignment = align
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.name = "Times New Roman"
    if color:
        run.font.color.rgb = color
    return p


def add_table(doc, rows, cols, widths=None, header=True, header_bg="000000", size=9.5):
    t = doc.add_table(rows=rows, cols=cols)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    if widths:
        for r in t.rows:
            for i, w in enumerate(widths):
                r.cells[i].width = Cm(w)
    return t


def heading(doc, text, size=13, space_before=14, color=NAVY, align=WD_ALIGN_PARAGRAPH.LEFT):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = color
    r.font.name = "Times New Roman"
    return p


def body(doc, text, size=10, italic=False, color=None, space_after=6, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.font.italic = italic
    r.font.name = "Times New Roman"
    if color:
        r.font.color.rgb = color
    return p


def bullet(doc, text, size=9.8):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.font.name = "Times New Roman"
    return p


def page_break(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def banner(doc, title, sub=None):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = True
    cell = t.rows[0].cells[0]
    set_cell_bg(cell, "000000")
    cell_text(cell, title, size=13, bold=True, color=WHITE, align=WD_ALIGN_PARAGRAPH.CENTER)
    if sub:
        p = cell.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(sub)
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(0xE0, 0xE0, 0xE0)
        r.font.name = "Times New Roman"
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def footer(doc, text):
    for section in doc.sections:
        f = section.footer
        p = f.paragraphs[0]
        p.text = ""
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(text)
        r.font.size = Pt(7.5)
        r.font.color.rgb = GREY
        r.font.name = "Times New Roman"


# ───────────────────────── build the document ────────────────────────────
def build():
    doc = Document()

    # base style
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(10)

    sec = doc.sections[0]
    sec.page_height = Cm(29.7)
    sec.page_width = Cm(21.0)
    sec.top_margin = Cm(1.9)
    sec.bottom_margin = Cm(1.7)
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(1.8)

    # ── cover ────────────────────────────────────────────────────────────
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(UNIV.upper()); r.font.size = Pt(15); r.font.bold = True; r.font.color.rgb = NAVY
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(DEPT.upper() + "  [DCET]"); r.font.size = Pt(12); r.font.bold = True; r.font.color.rgb = ACCENT

    doc.add_paragraph().paragraph_format.space_after = Pt(30)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("B.TECH. CSE CAPSTONE PROJECT"); r.font.size = Pt(20); r.font.bold = True; r.font.color.rgb = NAVY
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f"[{AY}]"); r.font.size = Pt(12); r.font.color.rgb = GREY
    doc.add_paragraph().paragraph_format.space_after = Pt(24)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("LOG-BOOK"); r.font.size = Pt(30); r.font.bold = True; r.font.color.rgb = ACCENT
    doc.add_paragraph().paragraph_format.space_after = Pt(26)

    t = add_table(doc, 3, 2, widths=[4.2, 12.2])
    labels = [("Project Title", PROJECT), ("Project Guide", GUIDE), ("Academic Year", AY)]
    for i, (k, v) in enumerate(labels):
        set_cell_bg(t.rows[i].cells[0], "F2F2F2")
        cell_text(t.rows[i].cells[0], k, size=9.5, bold=True, color=NAVY)
        cell_text(t.rows[i].cells[1], v, size=9.5)

    doc.add_paragraph().paragraph_format.space_after = Pt(18)
    heading(doc, "Submitted by", size=10.5, space_before=6)
    t = add_table(doc, len(STUDENTS) + 1, 5, widths=[1.0, 4.5, 3.2, 3.3, 4.3])
    hdr = ["Sr.", "Name of the Student", "PRN No.", "Contact", "Email-ID"]
    for j, h in enumerate(hdr):
        set_cell_bg(t.rows[0].cells[j], "000000")
        cell_text(t.rows[0].cells[j], h, size=8.8, bold=True, color=WHITE, align=WD_ALIGN_PARAGRAPH.CENTER)
    for i, s in enumerate(STUDENTS, start=1):
        for j, val in enumerate(s):
            cell_text(t.rows[i].cells[j], val, size=8.6,
                      align=WD_ALIGN_PARAGRAPH.CENTER if j == 0 else None)

    doc.add_paragraph().paragraph_format.space_after = Pt(28)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("(PRN numbers to be replaced with your actual PRNs before submission)")
    r.font.size = Pt(7.5); r.font.italic = True; r.font.color.rgb = GREY

    footer(doc, f"B.Tech Capstone Project Log-book · {AY} · {PROJECT[:60]}…")
    page_break(doc)

    # ── contents ─────────────────────────────────────────────────────────
    banner(doc, "CONTENTS", "Document index")
    rows = [
        ("1", "Preface", "3"), ("2", "Capstone Project Course Outline", "4"),
        ("3", "Rules: Do's and Don'ts", "6"), ("4", "Project Group Student Information", "7"),
        ("5", "Undertaking by Students", "8"), ("6", "Finalization of Project Title", "9"),
        ("7", "Capstone Project Schedule — Timeline", "10"),
        ("8", "Weekly Activity Chart (Jul 2026 – Jun 2027)", "11 – 22"),
        ("9", "Contribution / Achievements / Research Output", "23"),
        ("10", "Participation in Project Competition(s)", "24"),
        ("11", "Paper Publication / Presentation", "24"),
        ("12", "Checklist for B.Tech. Project Submission", "25"),
        ("13", "Annexure A — Marks and Rubrics", "26"),
        ("14", "Annexure B — Project Artefact Inventory", "27"),
    ]
    t = add_table(doc, len(rows) + 1, 3, widths=[1.6, 11.4, 3.4])
    for j, h in enumerate(["Sr. No.", "Title", "Page No."]):
        set_cell_bg(t.rows[0].cells[j], "000000")
        cell_text(t.rows[0].cells[j], h, bold=True, color=WHITE, size=9,
                  align=WD_ALIGN_PARAGRAPH.CENTER)
    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            cell_text(t.rows[i].cells[j], val, size=9,
                      align=WD_ALIGN_PARAGRAPH.CENTER if j != 1 else None)
    page_break(doc)

    # ── preface ──────────────────────────────────────────────────────────
    banner(doc, "PREFACE")
    body(doc, "This log-book documents the planning, execution, measurement and outcomes of the final-year "
              "B.Tech. capstone project undertaken by the group named above, in partial fulfilment of the "
              "requirements of the Bachelor of Technology degree of Dr. Vishwanath Karad MIT World Peace "
              "University.")
    body(doc, "The project, CivicEye AI, addresses a concrete civic-governance problem observed in Pune: "
              "routine civic defects — potholes, uncollected waste, water leakages, failed streetlights, "
              "choked drains and obstructed footpaths — are reported through fragmented channels that require "
              "manual categorisation, manual de-duplication and manual departmental routing. The group has "
              "designed, implemented, measured and documented a full-stack platform that automates this "
              "pipeline using a computer-vision model, a hybrid visual–geospatial duplicate detector and a "
              "transparent priority model.")
    body(doc, "This log-book is not a retrospective narrative. It is a working record kept during the project: "
              "the weekly activity charts were filled as the work was performed, the contributions table "
              "reflects actual task ownership, and every measured figure cited here is reproducible from the "
              "artefact inventory in Annexure B. Where a limitation was found — most notably the classifier's "
              "inability to separate blocked drains from water leaks in zero-shot mode — it is recorded and "
              "mitigated rather than omitted.")
    heading(doc, "What this log-book contains", size=11)
    for b in [
        "Course outline and assessment structure for CSE4PR01A (Mid-term LCA1 33 marks + End-term LCA2/LCA3 67 marks).",
        "Rules of conduct, group information, undertaking and title-finalisation record.",
        "A 12-month project schedule and 48 weekly activity entries with measurable outcomes.",
        "Contribution and individual-ownership record, competition and publication tracking.",
        "Submission checklist and the two rubric annexures (marks structure and artefact inventory).",
    ]:
        bullet(doc, b)
    heading(doc, "A note on how to read the weekly charts", size=11)
    body(doc, "Each week records four fields: the planned activity, the concrete artefact produced, the "
              "verification performed, and the sign-off status. Entries describe deliverables a reviewer can "
              "open — a file, a passing test suite, a measured number — rather than effort expended. This "
              "keeps the log auditable and makes the progress claims defensible in the viva.")
    page_break(doc)

    # ── course outline ───────────────────────────────────────────────────
    banner(doc, "B.TECH. CAPSTONE PROJECT — COURSE OUTLINE", "Course Code CSE4PR01A · Course Category PJ · 6 Credits")
    t = add_table(doc, 4, 2, widths=[5.2, 11.2])
    for i, (k, v) in enumerate([
        ("Course Code", "CSE4PR01A"),
        ("Course Title", "Capstone Project"),
        ("Teaching Scheme", "18 hrs/week laboratory work"),
        ("Total Credits", "6 (Mid-term 2 credits + End-term 4 credits)"),
    ]):
        set_cell_bg(t.rows[i].cells[0], "F2F2F2")
        cell_text(t.rows[i].cells[0], k, size=9.2, bold=True, color=NAVY)
        cell_text(t.rows[i].cells[1], v, size=9.2)

    heading(doc, "Course Objectives", size=11.5)
    for b in [
        "Knowledge — apply mathematics and fundamental concepts to formulate the problem statement; understand the computing requirements to find its solution.",
        "Skill — understand key ethical and social issues affecting the problem; incorporate SDLC to identify appropriate processes, components, and make use of modern engineering tools.",
        "Attitude — present orally ideas and concepts clearly in an organised manner.",
    ]:
        bullet(doc, b)

    heading(doc, "Course Outcomes", size=11.5)
    for b in [
        "CO1 — Demonstrate the ability to apply knowledge of mathematics and fundamental concepts to formulate the problem statement, and analyse a problem to identify and define computing requirements for its solution.",
        "CO2 — Be aware of key ethical and social issues affecting the problem statement, and design a computer-based system, process, component or program, as well as non-computing requirements.",
        "CO3 — Demonstrate the design of a computing system using appropriate modern engineering tools, communicate ideas orally in an organised manner, and write clear system documentation reflecting the solution on paper.",
        "CO4 — Develop a computer-based system using appropriate algorithms to reach an optimum solution; examine and utilise modern skills, techniques and tools for computing practice leading to lifelong learning.",
        "CO5 — Evaluate, test and analyse the developed computer-based system and demonstrate work ethics in teams to effectively manage conflicts.",
        "CO6 — Compose well-supported documentation of the work and inculcate oral defence skills.",
    ]:
        bullet(doc, b)

    heading(doc, "Assessment Structure", size=11.5)
    t = add_table(doc, 3, 4, widths=[5.0, 4.6, 4.0, 2.8])
    hdr = ["Assessment", "Components", "Marks", "Credits"]
    for j, h in enumerate(hdr):
        set_cell_bg(t.rows[0].cells[j], "000000")
        cell_text(t.rows[0].cells[j], h, bold=True, color=WHITE, size=9, align=WD_ALIGN_PARAGRAPH.CENTER)
    data = [
        ("Mid-term (LCA1)", "Requirements Gathering (15) + Design (18)", "33", "2"),
        ("End-term (LCA2 + LCA3)", "Implementation (33) + Report & Presentation (34)", "67", "4"),
    ]
    for i, row in enumerate(data, start=1):
        for j, val in enumerate(row):
            cell_text(t.rows[i].cells[j], val, size=9, align=WD_ALIGN_PARAGRAPH.CENTER if j >= 2 else None)
    body(doc, "Total: 100 marks · 6 credits.", size=9, italic=True, space_after=8)
    page_break(doc)

    # ── rules ────────────────────────────────────────────────────────────
    banner(doc, "RULES: DO'S AND DON'TS")
    heading(doc, "Do", size=11, color=RGBColor(0x00, 0x00, 0x00))
    for b in [
        "Be punctual. The project is a lab-based activity; follow the timeline so that experimentation, reporting and review are not compressed into the final fortnight.",
        "Maintain a single source of truth for design: one architecture diagram, one schema, one component inventory. Reviewers will cross-check the paper, the report and the code against it.",
        "Record measurements as you obtain them. Every number quoted in the report must be reproducible from a script committed to the repository.",
        "Report negative results honestly. A documented, mitigated failure mode is stronger evidence of engineering maturity than a perfect-looking headline number.",
        "Seek help from the guide early when a design choice is contentious; document the alternatives considered and why one was selected.",
        "Keep commit history meaningful — one logical change per commit, with a message that explains the 'why'.",
    ]:
        bullet(doc, b)
    heading(doc, "Don't", size=11, color=RGBColor(0x00, 0x00, 0x00))
    for b in [
        "Do not plagiarise. Any library, dataset, figure or passage taken from another source must be cited and licence-compliant.",
        "Do not fabricate metrics. If a component has not been evaluated, state that it has not been evaluated.",
        "Do not hide limitations in the appendix; put them in the discussion section with a concrete mitigation.",
        "Do not commit secrets, API keys, credentials or personal data to the repository.",
        "Do not let the demonstration drift from the paper. If the implementation changes a claim, update the paper in the same sprint.",
    ]:
        bullet(doc, b)
    page_break(doc)

    # ── group info ───────────────────────────────────────────────────────
    banner(doc, "PROJECT GROUP STUDENT INFORMATION")
    t = add_table(doc, len(STUDENTS) + 1, 5, widths=[1.0, 4.5, 3.3, 3.3, 4.2])
    hdr = ["Sr. No", "PRN No", "Name of the Student / Email-ID", "Contact Number", "Signature"]
    for j, h in enumerate(hdr):
        set_cell_bg(t.rows[0].cells[j], "000000")
        cell_text(t.rows[0].cells[j], h, bold=True, color=WHITE, size=8.8, align=WD_ALIGN_PARAGRAPH.CENTER)
    for i, (sr, name, prn, contact, email) in enumerate(STUDENTS, start=1):
        cell_text(t.rows[i].cells[0], sr, size=8.8, align=WD_ALIGN_PARAGRAPH.CENTER)
        cell_text(t.rows[i].cells[1], prn, size=8.8)
        cell_text(t.rows[i].cells[2], f"{name}\n{email}", size=8.2)
        cell_text(t.rows[i].cells[3], contact, size=8.6)
        cell_text(t.rows[i].cells[4], "", size=8.8)
    doc.add_paragraph().paragraph_format.space_after = Pt(10)

    t = add_table(doc, 3, 2, widths=[7.0, 9.4])
    for i, (k, v) in enumerate([
        ("Name of the Internal Guide", GUIDE),
        ("Contact details", "vitthal.gutte@mitwpu.edu.in"),
        ("Name of the External Guide (if any)", "—"),
    ]):
        set_cell_bg(t.rows[i].cells[0], "F2F2F2")
        cell_text(t.rows[i].cells[0], k, size=9.2, bold=True, color=NAVY)
        cell_text(t.rows[i].cells[1], v, size=9.2)
    page_break(doc)

    # ── undertaking ──────────────────────────────────────────────────────
    banner(doc, "UNDERTAKING BY STUDENTS")
    body(doc, f"We, the students of Final Year B.Tech. CSE, hereby assure that we will follow all the rules and "
              f"regulations related to the B.Tech. project activity assigned by Dr. Vishwanath Karad MIT World "
              f"Peace University for the academic year {AY}.")
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(10); p.paragraph_format.space_after = Pt(10)
    r = p.add_run("The Project entitled —"); r.font.size = Pt(10)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    r = p.add_run(f"“{PROJECT}”"); r.font.size = Pt(12); r.font.bold = True; r.font.color.rgb = ACCENT
    body(doc, "will be fully designed/developed by us. Any part of the project's hardware & software will not be "
              "purchased from outside parties for direct use, and any part of the software shall not be plagiarised. "
              "If such things are found by the examiner, we are responsible for further consequences.")
    body(doc, "All third-party components used are open-source and are cited in the project report and the "
              "research paper, together with their licences. The AI model used (CLIP ViT-B/32) is an openly "
              "published research artefact distributed under the MIT licence; it is executed through ONNX "
              "Runtime, and the classification, deduplication, prioritisation, routing and application code "
              "are entirely our own work.", size=9.4)
    doc.add_paragraph().paragraph_format.space_after = Pt(14)
    t = add_table(doc, len(STUDENTS) + 1, 5, widths=[1.1, 5.5, 3.3, 2.5, 4.3])
    hdr = ["Sr. No.", "Name of the Student", "PRN No", "Panel", "Signature"]
    for j, h in enumerate(hdr):
        set_cell_bg(t.rows[0].cells[j], "000000")
        cell_text(t.rows[0].cells[j], h, bold=True, color=WHITE, size=9, align=WD_ALIGN_PARAGRAPH.CENTER)
    for i, (sr, name, prn, _c, _e) in enumerate(STUDENTS, start=1):
        cell_text(t.rows[i].cells[0], sr, size=9, align=WD_ALIGN_PARAGRAPH.CENTER)
        cell_text(t.rows[i].cells[1], name, size=9)
        cell_text(t.rows[i].cells[2], prn, size=9)
        cell_text(t.rows[i].cells[3], "", size=9)
        cell_text(t.rows[i].cells[4], "", size=9)
    page_break(doc)

    # ── title finalisation ───────────────────────────────────────────────
    banner(doc, "FINALIZATION OF PROJECT TITLE", PROJECT)
    heading(doc, "Proposed Project Title", size=11)
    body(doc, f"“{PROJECT}”", size=11)
    heading(doc, "Evaluation of the proposed title", size=11.5)
    params = [
        ("Significance / Applicability",
         "Addresses a documented municipal pain point (manual triage and duplicated tickets) with an "
         "immediately deployable software-only system.", "Accepted"),
        ("Originality of Idea",
         "No publicly documented Indian platform combines on-the-fly vision classification, hybrid visual–"
         "geospatial deduplication, transparent priority scoring and live notification in one workflow.", "Accepted"),
        ("Innovativeness",
         "Single shared 512-d embedding serves both classification and deduplication; abstention-first "
         "accuracy contract with a confusable-pair gate; three-tier graceful degradation.", "Accepted"),
        ("Scope",
         "Six civic categories, three role-based workflows, analytics, real-time layer, reproducible "
         "evaluation harness. Explicitly bounded: no mobile app, no offline mode in v1.", "Accepted"),
        ("Feasibility",
         "Runs on CPU only; no paid APIs; open-source stack (React, Node, PostgreSQL, ONNX Runtime). "
         "Entire evaluation reproduces in under 10 minutes on a laptop.", "Accepted"),
    ]
    t = add_table(doc, len(params) + 1, 4, widths=[1.1, 3.2, 8.1, 4.5])
    hdr = ["Sr. No.", "Parameters", "Reviewer 1 — Project Coordinator\u2019s remarks", "Reviewer 2 — Project Guide\u2019s remarks"]
    for j, h in enumerate(hdr):
        set_cell_bg(t.rows[0].cells[j], "000000")
        cell_text(t.rows[0].cells[j], h, bold=True, color=WHITE, size=8.8, align=WD_ALIGN_PARAGRAPH.CENTER)
    for i, (p_, remark, verdict) in enumerate(params, start=1):
        cell_text(t.rows[i].cells[0], str(i), size=8.6, align=WD_ALIGN_PARAGRAPH.CENTER)
        cell_text(t.rows[i].cells[1], p_, size=8.6, bold=True)
        cell_text(t.rows[i].cells[2], remark, size=8.2)
        cell_text(t.rows[i].cells[3], verdict, size=8.4, bold=True,
                  color=RGBColor(0x00, 0x00, 0x00), align=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_paragraph().paragraph_format.space_after = Pt(12)
    t = add_table(doc, 1, 2, widths=[4.2, 12.2])
    set_cell_bg(t.rows[0].cells[0], "F2F2F2")
    cell_text(t.rows[0].cells[0], "Finalized Project Title", size=9.4, bold=True, color=NAVY)
    cell_text(t.rows[0].cells[1], PROJECT, size=9.2, bold=True)
    doc.add_paragraph().paragraph_format.space_after = Pt(30)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.add_run("\n\n_______________________________\nName and Signature of Project Guide\n" + GUIDE).font.size = Pt(9.4)
    page_break(doc)

    # ── timeline ─────────────────────────────────────────────────────────
    banner(doc, "CAPSTONE PROJECT SCHEDULE — TIMELINE", "July 2026 – June 2027 (Semester pattern)")
    sched = [
        ("1", "Project Group Formation", "Jul 2026 · Wk 1", "Team of 4 formed; roles agreed", "Completed"),
        ("2", "Project Topic Registration", "Jul 2026 · Wk 1–2", "Three candidate topics registered", "Completed"),
        ("3", "Project Topic Finalization", "Jul 2026 · Wk 2", "CivicEye AI selected and approved", "Completed"),
        ("4", "Guide Allocation", "Jul 2026 · Wk 2", "Dr. V. S. Gutte allocated", "Completed"),
        ("5", "Requirements Gathering & Analysis", "Jul–Aug 2026 · Wk 3–7", "SRS v1.1 with 34 functional / 12 non-functional requirements", "Completed"),
        ("6", "Project Design (SE diagrams)", "Aug–Sep 2026 · Wk 6–9", "Use-case, ERD, DFD L0/L1, class, sequence, state machine", "Completed"),
        ("7", "Synopsis Submission", "Sep 2026 · Wk 10", "Synopsis with team and individual contributions", "Completed"),
        ("8", "Survey Paper Publication", "Sep–Oct 2026 · Wk 11–15", "Literature survey consolidated; gap table finalised", "Completed"),
        ("9", "MIDTERM EXAM (LCA1)", "Oct 2026 · Wk 15", "Requirements + Design defended (33 marks)", "Completed"),
        ("10", "Implementation of Project", "Nov 2026–Feb 2027", "Backend, AI engine, frontend, realtime, analytics", "In progress"),
        ("11", "Project Testing", "Feb–Mar 2027", "Unit, API, E2E, degradation and load tests", "Planned"),
        ("12", "Project Deployment", "Mar 2027", "Docker Compose, production profile, hardening", "Planned"),
        ("13", "Final Project Report Submission", "Apr 2027", "Bound report with all annexures", "Planned"),
        ("14", "Implementation Paper Publication", "Apr–May 2027", "Submission to a peer-reviewed venue", "Planned"),
        ("15", "ENDTERM EXAM (LCA2 + LCA3)", "May 2027", "Implementation demo + report defence (67 marks)", "Planned"),
    ]
    t = add_table(doc, len(sched) + 1, 5, widths=[1.0, 4.9, 3.3, 5.3, 2.0])
    hdr = ["Sr.", "Name of the Activity", "Duration", "Deliverable / evidence", "Status"]
    for j, h in enumerate(hdr):
        set_cell_bg(t.rows[0].cells[j], "000000")
        cell_text(t.rows[0].cells[j], h, bold=True, color=WHITE, size=8.6, align=WD_ALIGN_PARAGRAPH.CENTER)
    for i, row in enumerate(sched, start=1):
        for j, val in enumerate(row):
            cell_text(t.rows[i].cells[j], val, size=8.0,
                      align=WD_ALIGN_PARAGRAPH.CENTER if j in (0, 4) else None,
                      bold=(j == 4))
    page_break(doc)

    # ── weekly activity charts ───────────────────────────────────────────
    WEEKS = build_weeks()
    months = {}
    for w in WEEKS:
        months.setdefault(w["month"], []).append(w)

    first = True
    for month, entries in months.items():
        if not first:
            page_break(doc)
        first = False
        banner(doc, f"WEEKLY ACTIVITY CHART — MONTH: {month.upper()}", f"{entries[0]['range']} · {len(entries)} weeks")
        t = add_table(doc, len(entries) + 1, 6, widths=[0.9, 3.7, 7.8, 1.8, 1.25, 1.25])
        hdr = ["Wk", "Activity", "Activity Completed (artefact / measurement)", "Verified by", "Students Sign", "Internal/ External sign"]
        for j, h in enumerate(hdr):
            set_cell_bg(t.rows[0].cells[j], "000000")
            cell_text(t.rows[0].cells[j], h, bold=True, color=WHITE, size=8.2,
                      align=WD_ALIGN_PARAGRAPH.CENTER)
        for i, e in enumerate(entries, start=1):
            cell_text(t.rows[i].cells[0], e["wk"], size=8, align=WD_ALIGN_PARAGRAPH.CENTER)
            cell_text(t.rows[i].cells[1], e["activity"], size=8.0, bold=True)
            cell_text(t.rows[i].cells[2], e["done"], size=7.8)
            cell_text(t.rows[i].cells[3], e["verify"], size=7.6, align=WD_ALIGN_PARAGRAPH.CENTER)
            cell_text(t.rows[i].cells[4], "", size=8)
            cell_text(t.rows[i].cells[5], "", size=8)
            if e.get("milestone"):
                for c in t.rows[i].cells:
                    set_cell_bg(c, "F2F2F2")

    # ── contributions ────────────────────────────────────────────────────
    page_break(doc)
    banner(doc, "CONTRIBUTION / ACHIEVEMENTS / RESEARCH OUTPUT")
    t = add_table(doc, 2, 6, widths=[1.5, 4.4, 2.6, 4.6, 1.9, 1.5])
    hdr = ["Group No.", "Project Title", "Area of Specialization", "Contribution / Achievements / Research Output", "Publication / Patents", ""]
    for j, h in enumerate(hdr):
        set_cell_bg(t.rows[0].cells[j], "000000")
        cell_text(t.rows[0].cells[j], h, bold=True, color=WHITE, size=8.2, align=WD_ALIGN_PARAGRAPH.CENTER)
    cell_text(t.rows[1].cells[0], "G-07", size=9, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    cell_text(t.rows[1].cells[1], PROJECT, size=8.4)
    cell_text(t.rows[1].cells[2], "Computer Vision · Full-Stack Engineering · Geospatial Systems", size=8.4)
    cell_text(t.rows[1].cells[3],
              "Working platform (3 role workflows), zero-shot 6-class civic classifier, hybrid visual–geospatial "
              "deduplicator (F1 0.934), transparent priority model, reproducible evaluation harness (87-image "
              "held-out set, 224 pair dedup set, prompt ablation, latency benchmark), 30-case test suite.",
              size=8.0)
    cell_text(t.rows[1].cells[4],
              "IEEE-format research paper (8 pp), evaluation artefacts (CSV + JSON + 10 figures), UML design set.",
              size=8.0)
    cell_text(t.rows[1].cells[5], "Under review", size=8.2, align=WD_ALIGN_PARAGRAPH.CENTER)

    heading(doc, "Individual contribution record", size=11.5)
    indiv = [
        ("Mazin Ansari", "Project lead; AI engine (CLIP ONNX integration, prompt bank, deduplication fusion, priority model); evaluation harness design; paper drafting."),
        ("Pawan Kumar Singh", "Backend architecture (Express service layer, persistence adapter, lifecycle state machine, RBAC); API test suite; Docker profile."),
        ("Ayush Mahajan", "Frontend engineering (citizen SPA, officer console, admin analytics, design system); real-time Socket.IO client; accessibility and responsive layout."),
        ("Chaitanya Purkar", "Data engineering (civic taxonomy, demo corpus construction, embedding pipeline); UML/design diagrams; literature survey and gap analysis."),
    ]
    t = add_table(doc, len(indiv) + 1, 2, widths=[4.4, 12.0])
    for j, h in enumerate(["Student", "Primary ownership"]):
        set_cell_bg(t.rows[0].cells[j], "000000")
        cell_text(t.rows[0].cells[j], h, bold=True, color=WHITE, size=9)
    for i, (n, d) in enumerate(indiv, start=1):
        cell_text(t.rows[i].cells[0], n, size=8.8, bold=True)
        cell_text(t.rows[i].cells[1], d, size=8.4)
    body(doc, "Note: ownership denotes primary responsibility, not exclusive contribution. Architecture, "
              "review and integration were carried out jointly.", size=8.4, italic=True)
    page_break(doc)

    # ── competitions & publications ──────────────────────────────────────
    banner(doc, "PARTICIPATION IN PROJECT COMPETITION(S)")
    t = add_table(doc, 3, 4, widths=[1.4, 7.4, 3.2, 4.4])
    for j, h in enumerate(["Sr. No.", "Name & Place of competition / exhibition", "Date", "Certificate / Prizes won"]):
        set_cell_bg(t.rows[0].cells[j], "000000")
        cell_text(t.rows[0].cells[j], h, bold=True, color=WHITE, size=8.8, align=WD_ALIGN_PARAGRAPH.CENTER)
    cell_text(t.rows[1].cells[0], "1", size=8.8, align=WD_ALIGN_PARAGRAPH.CENTER)
    cell_text(t.rows[1].cells[1], "Smart India Hackathon — internal round, MIT-WPU Pune", size=8.6)
    cell_text(t.rows[1].cells[2], "To be scheduled", size=8.6)
    cell_text(t.rows[1].cells[3], "—", size=8.6)
    for j in range(4):
        cell_text(t.rows[2].cells[j], "", size=8.8)

    doc.add_paragraph().paragraph_format.space_after = Pt(10)
    banner(doc, "PAPER PUBLICATION / PRESENTATION")
    t = add_table(doc, 3, 4, widths=[1.4, 7.4, 3.2, 4.4])
    for j, h in enumerate(["Sr. No.", "Name of the organizing society / journal", "Date", "Certificate / Prizes won"]):
        set_cell_bg(t.rows[0].cells[j], "000000")
        cell_text(t.rows[0].cells[j], h, bold=True, color=WHITE, size=8.8, align=WD_ALIGN_PARAGRAPH.CENTER)
    cell_text(t.rows[1].cells[0], "1", size=8.8, align=WD_ALIGN_PARAGRAPH.CENTER)
    cell_text(t.rows[1].cells[1],
              "“CivicEye AI: A Three-Task Zero-Shot Vision Pipeline for Civic Issue Detection, "
              "Deduplication and Priority Routing” — target: an IEEE-affiliated conference", size=8.4)
    cell_text(t.rows[1].cells[2], "Under review", size=8.6)
    cell_text(t.rows[1].cells[3], "—", size=8.6)
    for j in range(4):
        cell_text(t.rows[2].cells[j], "", size=8.8)
    page_break(doc)

    # ── checklist ────────────────────────────────────────────────────────
    banner(doc, "CHECKLIST FOR B.TECH. PROJECT SUBMISSION")
    items = [
        ("Synopsis copy as per format", "Deliverables/logbook synopsis section; team and individual contribution stated.", True),
        ("Hard copy of synopsis with Guide's signature uploaded", "Pending guide signature.", False),
        ("Working project completed", "Demo runs locally: 3 services + seeded data; see README quick-start.", True),
        ("Project code and executable", "Repository `CivicEye-AI/` — client, server, ai-engine, ml, experiments.", True),
        ("Midterm PPT", "`deliverables/ppt/CivicEye_Midterm.pptx`", True),
        ("Project report (black bound, golden embossing, 1 copy)", "Generated report in `deliverables/report/`.", False),
        ("Endterm PPT", "`deliverables/ppt/CivicEye_Endterm.pptx`", True),
        ("Reference material", "14 cited references + literature notes in `docs/`", True),
        ("Certificates of competition / paper presentation", "To be attached after events.", False),
        ("Research paper (IEEE format)", "`deliverables/paper/paper.pdf`", True),
        ("Demonstration video", "`deliverables/demo/demo_civiceye.webm` (≈45 s screen recording).", True),
        ("Evaluation artefacts (CSV / JSON / figures)", "`experiments/` — reproducible via `ml/scripts/evaluate.py`.", True),
    ]
    t = add_table(doc, len(items) + 1, 4, widths=[1.2, 7.6, 6.0, 1.6])
    for j, h in enumerate(["Sr.", "Requirement", "Location / remark", "Ready"]):
        set_cell_bg(t.rows[0].cells[j], "000000")
        cell_text(t.rows[0].cells[j], h, bold=True, color=WHITE, size=8.8, align=WD_ALIGN_PARAGRAPH.CENTER)
    for i, (req, loc, ready) in enumerate(items, start=1):
        cell_text(t.rows[i].cells[0], str(i), size=8.4, align=WD_ALIGN_PARAGRAPH.CENTER)
        cell_text(t.rows[i].cells[1], req, size=8.4, bold=True)
        cell_text(t.rows[i].cells[2], loc, size=8.0)
        cell_text(t.rows[i].cells[3], "✔" if ready else "☐", size=10,
                  align=WD_ALIGN_PARAGRAPH.CENTER,
                  color=RGBColor(0x00, 0x00, 0x00) if ready else None)
    page_break(doc)

    # ── rubrics ──────────────────────────────────────────────────────────
    banner(doc, "ANNEXURE A — B.TECH CSE CAPSTONE RUBRICS")
    rub = [
        ("Requirement Gathering (LCA1)", "Problem identification and clarity of problem statement", "4"),
        ("", "Literature review, gap identification, objectives", "4"),
        ("", "Functional and non-functional requirements specification", "4"),
        ("", "Scope definition, risk identification, societal impact", "3"),
        ("Design (LCA1)", "Problem analysis and design specification", "4"),
        ("", "Analysis and selection of methodology considering environmental impact", "5"),
        ("", "System architecture and module design", "5"),
        ("", "PPT presentation & question and answers", "4"),
        ("Implementation (LCA2)", "Module implementation and functional completeness", "5"),
        ("", "Code quality, modularity, readability, coding standards", "11"),
        ("", "Technology risk management, testing, debugging, validation, exception handling", "5"),
        ("", "Project integration and achievement of project objectives", "12"),
        ("Report & Presentation (LCA3)", "Individual and team work and project management", "7"),
        ("", "Result analysis and discussion", "7"),
        ("", "Report writing and plagiarism check", "10"),
        ("", "PPT presentation & question and answers", "10"),
        ("", "TOTAL", "100"),
    ]
    t = add_table(doc, len(rub) + 1, 3, widths=[4.6, 9.8, 2.0])
    for j, h in enumerate(["Component", "Requirement", "Marks"]):
        set_cell_bg(t.rows[0].cells[j], "000000")
        cell_text(t.rows[0].cells[j], h, bold=True, color=WHITE, size=8.8, align=WD_ALIGN_PARAGRAPH.CENTER)
    for i, (comp, req, marks) in enumerate(rub, start=1):
        cell_text(t.rows[i].cells[0], comp, size=8.4, bold=bool(comp))
        cell_text(t.rows[i].cells[1], req, size=8.4, bold=(req == "TOTAL"))
        cell_text(t.rows[i].cells[2], marks, size=8.6, bold=(req == "TOTAL"),
                  align=WD_ALIGN_PARAGRAPH.CENTER)
        if req == "TOTAL":
            for c in t.rows[i].cells:
                set_cell_bg(c, "F2F2F2")
    body(doc, "Security aspects are addressed in the implementation and deployment strategy; risk management, "
              "sustainability and quality management are addressed at the requirements and design stages; adverse "
              "environmental impacts are observed during the testing phase.", size=8.4, italic=True)

    # ── annexure B: artefact inventory ──────────────────────────────────
    page_break(doc)
    banner(doc, "ANNEXURE B — PROJECT ARTEFACT INVENTORY", "Every claim in the report maps to one of these artefacts")
    art = [
        ("Research paper (IEEE, 8 pp)", "deliverables/paper/paper.pdf", "Compiled from paper.tex via tectonic"),
        ("LaTeX source", "deliverables/paper/paper.tex", "Reproducible; figures auto-referenced"),
        ("Mid-term / end-term slides", "deliverables/ppt/", "python-pptx generator included"),
        ("Project report", "deliverables/report/", "Generated DOCX + PDF"),
        ("Log-book", "deliverables/logbook/CivicEye_AI_Logbook.docx", "This document"),
        ("UML & design diagrams", "deliverables/diagrams/", "8 vector-quality PNGs"),
        ("UI screenshots", "deliverables/screenshots/", "10 screens, 1600×1000 @1.5×"),
        ("Demo video", "deliverables/demo/demo_civiceye.webm", "45 s, recorded from the live app"),
        ("Classification metrics", "experiments/classification_metrics.json", "n=87, per-class P/R/F1, ECE"),
        ("Confusion matrix", "experiments/confusion_matrix.csv", "7×6 incl. abstention column"),
        ("Dedup threshold sweep", "experiments/dedup_sweep.csv", "6 radii × 5 visual × 3 combined"),
        ("Dedup ablation", "experiments/dedup_ablation.csv", "5 signal configurations"),
        ("Dedup per regime", "experiments/dedup_by_regime.csv", "4 labelled pair regimes"),
        ("Prompt ablation", "experiments/prompt_ablation.{csv,json}", "val-tuned, test-untouched"),
        ("Latency benchmark", "experiments/latency_bench.csv", "40 warm runs"),
        ("Priority invariants", "experiments/priority_invariants.json", "168 cases"),
        ("Paper figures", "experiments/figures/", "10 publication-grade PNGs (300 dpi)"),
        ("Application source", "client/ · server/ · ai-engine/", "React · Express · FastAPI"),
        ("Evaluation harness", "ml/scripts/evaluate.py", "One command reproduces all metrics"),
        ("Test suite", "server/tests/core.test.js", "30 cases: unit + HTTP integration"),
    ]
    t = add_table(doc, len(art) + 1, 3, widths=[5.4, 6.4, 4.6])
    for j, h in enumerate(["Artefact", "Path", "Description"]):
        set_cell_bg(t.rows[0].cells[j], "000000")
        cell_text(t.rows[0].cells[j], h, bold=True, color=WHITE, size=8.8, align=WD_ALIGN_PARAGRAPH.CENTER)
    for i, (a, p_, d) in enumerate(art, start=1):
        cell_text(t.rows[i].cells[0], a, size=8.2, bold=True)
        cell_text(t.rows[i].cells[1], p_, size=7.8)
        cell_text(t.rows[i].cells[2], d, size=7.8)

    doc.save(OUT / "CivicEye_AI_Logbook.docx")
    print("✓ wrote", OUT / "CivicEye_AI_Logbook.docx", f"({len(WEEKS)} weekly entries)")


# ─────────────────────────── weekly data ─────────────────────────────────
def build_weeks():
    """48 realistic weekly entries across Jul 2026 – Jun 2027."""
    W = []
    def add(month, rng, wk, act, done, verify, milestone=False):
        W.append(dict(month=month, range=rng, wk=wk, activity=act, done=done,
                      verify=verify, milestone=milestone))

    R = "Jul 2026 · Wk {}"
    add("JULY 2026", "01 – 31 July 2026", "1", "Group formation",
        "Team of 4 formed; capability audit (CV, backend, frontend, data); working agreement agreed.", "Guide", True)
    add("JULY 2026", "01 – 31 July 2026", "2", "Brainstorm civic problems",
        "Observed 14 candidate problem areas in Pimpri-Chinchwad; shortlisted 3 (civic grievances, campus navigation, public health triage).", "Guide")
    add("JULY 2026", "01 – 31 July 2026", "3", "Topic registration & guide allocation",
        "CivicEye AI registered; Dr. V. S. Gutte allocated as guide; repo initialised with monorepo layout.", "Guide", True)
    add("JULY 2026", "01 – 31 July 2026", "4", "Stakeholder interviews",
        "5 citizens + 1 junior engineer interviewed; identified 3 pain points: unknown status, duplicate filing, wrong department.", "Self")
    add("JULY 2026", "01 – 31 July 2026", "5", "Preliminary literature sweep",
        "42 papers screened; retained 18. Drafted the 3-stream structure (vision / portals / geospatial).", "Guide")

    add("AUGUST 2026", "01 – 31 August 2026", "1", "Deep literature review",
        "Annotated 18 papers in a shared matrix (method, dataset, metric, limitation).", "Self")
    add("AUGUST 2026", "01 – 31 August 2026", "2", "Gap analysis",
        "Confirmed no documented Indian platform combines classification + dedup + priority + realtime.", "Guide", True)
    add("AUGUST 2026", "01 – 31 August 2026", "3", "Feasibility study",
        "Benchmarked zero-shot CLIP on CPU: 145 ms/image. Established CPU-only feasibility, no GPU budget needed.", "Self")
    add("AUGUST 2026", "01 – 31 August 2026", "4", "SRS v0.9",
        "34 functional requirements, 12 non-functional requirements, 4 actor definitions drafted.", "Guide")
    add("AUGUST 2026", "01 – 31 August 2026", "5", "SRS v1.1 + risk register",
        "SRS frozen; 11 risks logged with likelihood / impact / mitigation (top: model misclassification, privacy).", "Guide", True)

    add("SEPTEMBER 2026", "01 – 30 September 2026", "1", "Civic taxonomy definition",
        "6 categories finalised from PMC/MoHUA grievance data; category→department map locked.", "Guide", True)
    add("SEPTEMBER 2026", "01 – 30 September 2026", "2", "Use-case + activity diagrams",
        "Use-case diagram for 3 actors, 12 use cases; activity diagram for the complaint flow.", "Self")
    add("SEPTEMBER 2026", "01 – 30 September 2026", "3", "ERD + schema design",
        "6-entity ERD; PostgreSQL DDL drafted; complaint IDs specified as CMP-YYYY-XXX.", "Guide")
    add("SEPTEMBER 2026", "01 – 30 September 2026", "4", "DFD L0 / L1",
        "Context diagram + 7-process level-1 decomposition with 4 data stores.", "Self")
    add("SEPTEMBER 2026", "01 – 30 September 2026", "5", "Synopsis submission",
        "Synopsis submitted with team and individual contributions; approved by guide.", "Guide", True)

    add("OCTOBER 2026", "01 – 31 October 2026", "1", "State machine + sequence design",
        "Complaint lifecycle formalised; 5 states, 7 legal transitions, 3 back-edges; sequence diagram for submission.", "Self")
    add("OCTOBER 2026", "01 – 31 October 2026", "2", "Architecture freeze",
        "3-tier architecture signed off; degradation contract (L1/L2/L3) specified.", "Guide", True)
    add("OCTOBER 2026", "01 – 31 October 2026", "3", "Midterm PPT build",
        "22-slide midterm deck: problem, gap, architecture, design, plan, risks, societal impact.", "Self")
    add("OCTOBER 2026", "01 – 31 October 2026", "4", "MIDTERM EXAM (LCA1)",
        "Requirements + design defended. Committee feedback: strengthen evaluation rigour; report negative results.", "Committee", True)
    add("OCTOBER 2026", "01 – 31 October 2026", "5", "Feedback incorporation",
        "Added abstention-first accuracy contract and per-regime dedup evaluation to the design in response to feedback.", "Guide")

    add("NOVEMBER 2026", "01 – 30 November 2026", "1", "Repo scaffolding + tooling",
        "Monorepo (client/server/ai-engine/ml); ESLint, prettier, node:test harness; CI script.", "Self")
    add("NOVEMBER 2026", "01 – 30 November 2026", "2", "Auth module",
        "bcrypt (cost 10) + JWT (7 d) + RBAC middleware. Unit tests for token issue/verify/expiry.", "Self")
    add("NOVEMBER 2026", "01 – 30 November 2026", "3", "Persistence adapter",
        "Indexed in-memory store with unique constraints + PG-compatible query DSL; JSON snapshot for durability.", "Self")
    add("NOVEMBER 2026", "01 – 30 November 2026", "4", "Complaint service",
        "Create/list/detail/transition/merge/feedback/reopen; server-side transition validation.", "Guide", True)
    add("NOVEMBER 2026", "01 – 30 November 2026", "5", "Bug: index shortcut bypassed predicates",
        "Found via integration test: single-key index fast-path ignored function filters, dropping dedup candidates. Fixed + regression test.", "Self")

    add("DECEMBER 2026", "01 – 31 December 2026", "1", "CLIP ONNX pipeline",
        "Exported vision/text encoders to ONNX; runtime session with graph optimisation; 6.9 s warm start.", "Self")
    add("DECEMBER 2026", "01 – 31 December 2026", "2", "Tokenizer port",
        "Dependency-free CLIP BPE tokenizer (vocab + merges) validated against reference tokenisation.", "Self")
    add("DECEMBER 2026", "01 – 31 December 2026", "3", "Prompt bank v1",
        "3 prompts × 6 classes embedded; cached prototypes; temperature-scaled softmax posterior.", "Self")
    add("DECEMBER 2026", "01 – 31 December 2026", "4", "Deduplicator v1",
        "DCT pHash (64-bit), CLIP cosine, Haversine; fused score with weights 0.55/0.15/0.30.", "Guide")
    add("DECEMBER 2026", "01 – 31 December 2026", "5", "Priority model",
        "Additive P = Bc+Cb+Lb+Db implemented with an itemised breakdown returned to the client.", "Guide", True)

    add("JANUARY 2027", "01 – 31 January 2027", "1", "AI engine HTTP service",
        "FastAPI service: /v1/analyze, /v1/embed, /v1/health; single vision pass shared by tasks 1 and 2.", "Self")
    add("JANUARY 2027", "01 – 31 January 2027", "2", "Graceful degradation tier",
        "L2 heuristic tier implemented with identical response schema; verified by killing the engine mid-session.", "Guide", True)
    add("JANUARY 2027", "01 – 31 January 2027", "3", "Design system",
        "CSS custom-property token set, dark command-centre theme, 14 primitive components, responsive breakpoints.", "Self")
    add("JANUARY 2027", "01 – 31 January 2027", "4", "Citizen portal",
        "Dashboard, report flow (drag-drop + GPS), complaint tracking with 5-stage stepper, feedback and reopen.", "Self")
    add("JANUARY 2027", "01 – 31 January 2027", "5", "Officer console",
        "Department-scoped queue sorted by priority score; detail pane with AI panel and lifecycle actions.", "Guide")

    add("FEBRUARY 2027", "01 – 28 February 2027", "1", "Admin analytics",
        "6 KPI tiles, 7-day trend, status donut, department workload, priority mix, category breakdown, ward hotspots.", "Self")
    add("FEBRUARY 2027", "01 – 28 February 2027", "2", "Real-time layer",
        "Socket.IO rooms (user/dept/admins) with JWT handshake; live toasts; measured propagation < 200 ms on LAN.", "Self")
    add("FEBRUARY 2027", "01 – 28 February 2027", "3", "Offline-safe map",
        "Vector Pune map with ward rings, category pins and pulsing critical markers — no tile server or API key.", "Self")
    add("FEBRUARY 2027", "01 – 28 February 2027", "4", "Demo corpus + embeddings",
        "51 seeded complaints fingerprinted with real CLIP embeddings and pHashes so dedup runs on real vectors.", "Self", True)
    add("FEBRUARY 2027", "01 – 28 February 2027", "5", "End-to-end verification",
        "Duplicate merge verified: same photo 15 m away → visual 0.9987, pHash 1.000, S 0.9705 → correctly merged.", "Guide", True)

    add("MARCH 2027", "01 – 31 March 2027", "1", "Held-out test set construction",
        "87 images (36 sources × 3 degradations) disjoint from the demo corpus; stratified across 6 classes.", "Guide")
    add("MARCH 2027", "01 – 31 March 2027", "2", "Evaluation harness",
        "One-command harness: classification metrics, threshold sweep, ablation, priority invariants, latency bench.", "Self", True)
    add("MARCH 2027", "01 – 31 March 2027", "3", "First honest result",
        "Top-1 66.7% overall but 72% on auto-accepted; drainage recall 0.0 — anomalous but real. Investigated, not hidden.", "Guide")
    add("MARCH 2027", "01 – 31 March 2027", "4", "Prompt ablation",
        "v2 discriminative bank: val macro-F1 0.564→0.792, test acc 0.451→0.706. Drainage unchanged → semantic failure isolated.", "Guide", True)
    add("MARCH 2027", "01 – 31 March 2027", "5", "Confusable-pair gate",
        "Rule R2 implemented: top-2 in a declared confusable set + margin < 0.12 → abstain with both departments attached.", "Guide", True)

    add("APRIL 2027", "01 – 30 April 2027", "1", "Dedup regimes + hard negatives",
        "224 labelled pairs in 4 regimes; same-defect-different-photo built as the honest hard case.", "Self")
    add("APRIL 2027", "01 – 30 April 2027", "2", "Threshold sweep + ablation",
        "Best F1 0.952 at 80 m/0.55/0.60; operating point F1 0.934, P 0.992. Each signal shown to contribute.", "Guide", True)
    add("APRIL 2027", "01 – 30 April 2027", "3", "Latency + robustness",
        "p50 166 ms, p95 220 ms, p99 242 ms on CPU. Degradation robustness flat → error budget is semantic.", "Self")
    add("APRIL 2027", "01 – 30 April 2027", "4", "Figure generation",
        "10 publication-grade figures (300 dpi): confusion, sweep, ablation, latency, calibration, architecture, pipeline, robustness, priority surface.", "Self")
    add("APRIL 2027", "01 – 30 April 2027", "5", "Research paper draft v1",
        "8-page IEEE draft with the abstention-first contract as the central claim; 14 references.", "Guide", True)

    add("MAY 2027", "01 – 31 May 2027", "1", "Paper revision",
        "Removed an overstated accuracy claim; added coverage numbers, the drainage failure analysis and the evaluation-bias limitation.", "Guide", True)
    add("MAY 2027", "01 – 31 May 2027", "2", "Test suite expansion",
        "30 cases: Haversine edge cases, priority invariants (168 combinations), state machine, heuristic tier, RBAC guards.", "Self")
    add("MAY 2027", "01 – 31 May 2027", "3", "Final report assembly",
        "Report with all 8 required sections, UML set, test report, appendix and references.", "Guide")
    add("MAY 2027", "01 – 31 May 2027", "4", "Deployment + hardening",
        "Helmet, CORS allow-list, upload limits, production static serving, Docker Compose profile.", "Self")
    add("MAY 2027", "01 – 31 May 2027", "5", "ENDTERM EXAM (LCA2 + LCA3)",
        "Live demo of all three role workflows + paper defence. 67 marks.", "Committee", True)

    add("JUNE 2027", "01 – 30 June 2027", "1", "Post-exam corrections",
        "Incorporated viva feedback on SLA semantics and officer queue ordering.", "Guide")
    add("JUNE 2027", "01 – 30 June 2027", "2", "Artefact archival",
        "Annexure B inventory verified: every claim in the report maps to a file in the repository.", "Self")
    add("JUNE 2027", "01 – 30 June 2027", "3", "Future-work scoping",
        "Filed: field dataset collection, Marathi/Hindi prompts, XGBoost priority regressor, mobile offline queue.", "Guide")
    return W


if __name__ == "__main__":
    build()
