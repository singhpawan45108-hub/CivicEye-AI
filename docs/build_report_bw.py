"""
Build the MIT-WPU official-format BLACK-AND-WHITE project report.

    python3 docs/build_report_bw.py

Layout follows the university template:
  Cover → Certificate → Acknowledgement → Abstract → List of Figures →
  List of Tables → Contents → Chapters 1–10 → Applications → Conclusion →
  References → Publication Details → Appendices →
  PART B individual contribution (B.1–B.4) → Project to Outcome Mapping
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Inches, Pt

from report_bw_lib import (  # noqa: E402
    ASSETS, BODY_PT, BLACK, DIA_BW, FIG_BW, GREY_HDR, SHOT_BW, body, bullet,
    cell, code_block, data_table, figure, figure_caption, h1, h2, h3,
    body_compact, h_chapter, h_divider, make_table, page_break, row, shade, setup_section,
    table_caption, shaded_quote,
)

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments"
OUT = ROOT / "deliverables" / "report"

CM = json.loads((EXP / "classification_metrics.json").read_text())
DM = json.loads((EXP / "dedup_metrics.json").read_text())
LM = json.loads((EXP / "latency_metrics.json").read_text())
PA = json.loads((EXP / "prompt_ablation.json").read_text())
PI = json.loads((EXP / "priority_invariants.json").read_text())

OP = DM["operating_metrics"]

PROJECT = ("CivicEye AI – An AI-Powered Smart Civic Issue Detection "
           "and Management System")
GUIDE = "Dr. Vitthal Sadashiv Gutte"
PROGRAM_DIRECTOR = "Dr. Balaji M Patil"

STUDENTS = [
    ("MAZIN ANSARI", "1032221387", "ansari.mazin@mitwpu.edu.in",
     "AI engine, classification and deduplication research, evaluation harness"),
    ("PAWAN KUMAR SINGH", "1032221402", "pawan.singh@mitwpu.edu.in",
     "Backend architecture, lifecycle state machine, API and test suite"),
    ("AYUSH MAHAJAN", "1032221418", "ayush.mahajan@mitwpu.edu.in",
     "Front-end engineering, design system, real-time layer"),
    ("CHAITANYA PURKAR", "1032221431", "chaitanya.purkar@mitwpu.edu.in",
     "Civic taxonomy, corpus engineering, literature survey, UML design"),
]


def pct(x):
    return f"{100 * x:.1f}%"


def dec(x, n=3):
    return f"{x:.{n}f}"


# ══════════════════════════════════════════════════════════════════════════
def build():
    doc = Document()

    # normal style
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(BODY_PT)
    st.element.rPr.rFonts.set(
        __import__("docx").oxml.ns.qn("w:eastAsia"), "Times New Roman")

    # ── section 1: front matter with roman folios ──────────────────────
    sec1 = doc.sections[0]
    setup_section(sec1, folio_fmt="upperRoman", start=1, border=True)

    cover(doc)
    page_break(doc)

    certificate(doc)
    page_break(doc)

    acknowledgement(doc)
    page_break(doc)

    abstract(doc)
    page_break(doc)

    list_of_figures(doc)
    page_break(doc)

    list_of_tables(doc)
    page_break(doc)

    contents(doc)
    page_break(doc)

    abbreviations(doc)

    # ── section 2: body with arabic folios from 1 ──────────────────────
    sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_section(sec2, folio_fmt="decimal", start=1, border=True)

    chapter_1(doc)
    chapter_2(doc)
    chapter_3(doc)
    chapter_4(doc)
    chapter_5(doc)
    chapter_6(doc)
    chapter_7(doc)
    chapter_8(doc)
    chapter_9(doc)
    chapter_10(doc)
    applications(doc)
    conclusion_future(doc)
    references(doc)
    publication_details(doc)
    appendices(doc)
    part_b(doc)
    outcome_mapping(doc)

    doc.save(OUT / "CivicEye_AI_Project_Report_BW.docx")
    print("✓ wrote", OUT / "CivicEye_AI_Project_Report_BW.docx")


# ══════════════════════════════ FRONT MATTER ═════════════════════════════
def cover(doc):
    for _ in range(2):
        p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(18)
    p.add_run().add_picture(str(ASSETS / "mitwpu_dome_bw.png"),
                            width=Inches(2.35))

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run("Project Report"); r.font.name = "Times New Roman"
    r.font.size = Pt(19); r.font.bold = True

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run("on"); r.font.name = "Times New Roman"; r.font.size = Pt(12)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(22)
    p.paragraph_format.line_spacing = 1.3
    r = p.add_run("CivicEye AI – An AI-Powered Smart Civic Issue Detection "
                  "and Management System")
    r.font.name = "Times New Roman"; r.font.size = Pt(14); r.font.bold = True

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run("Submitted by"); r.font.name = "Times New Roman"; r.font.size = Pt(12)

    for name, prn, _e, _t in STUDENTS:
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(f"{name} - {prn}")
        r.font.name = "Times New Roman"; r.font.size = Pt(12); r.font.bold = True

    for _ in range(3):
        p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run("Under the Internal Guidance of")
    r.font.name = "Times New Roman"; r.font.size = Pt(12); r.font.bold = True

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(26)
    r = p.add_run(GUIDE)
    r.font.name = "Times New Roman"; r.font.size = Pt(12); r.font.bold = True

    for line, bold, size in [
        ("Department of Computer Engineering and Technology", True, 12),
        ("MIT World Peace University, Kothrud,", False, 11.5),
        ("Pune 411 038, Maharashtra - India", False, 11.5),
    ]:
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(5)
        r = p.add_run(line)
        r.font.name = "Times New Roman"; r.font.size = Pt(size); r.font.bold = bold

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(14)
    r = p.add_run("2026-2027")
    r.font.name = "Times New Roman"; r.font.size = Pt(12); r.font.bold = True


def certificate(doc):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(14)
    p.add_run().add_picture(str(ASSETS / "university_header_bw.png"),
                            width=Inches(5.4))

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(20)
    r = p.add_run("DEPARTMENT OF COMPUTER ENGINEERING AND TECHNOLOGY")
    r.font.name = "Times New Roman"; r.font.size = Pt(12.5); r.font.bold = True

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(20)
    r = p.add_run("C E R T I F I C A T E")
    r.font.name = "Times New Roman"; r.font.size = Pt(17); r.font.bold = True

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    r = p.add_run("This is to certify that,")
    r.font.name = "Times New Roman"; r.font.size = Pt(12)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    r = p.add_run("Mazin Ansari, Pawan Kumar Singh, Ayush Mahajan and Chaitanya Purkar")
    r.font.name = "Times New Roman"; r.font.size = Pt(12); r.font.bold = True

    body(doc,
         "of BTech. Computer Science & Engineering have submitted their Capstone "
         "Project Report titled “CivicEye AI – An AI-Powered Smart Civic Issue "
         "Detection and Management System” towards fulfilment of the requirement "
         "for the Degree – Bachelor of Technology in Computer Science & "
         "Engineering for the academic year 2026-2027.",
         size=12, line_spacing=1.5)

    for _ in range(4):
        p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0)

    t = make_table(doc, 1, 2, [7.6, 7.6], header=False)
    t.style = "Normal Table"
    for j, (name, role) in enumerate([(GUIDE, "Project Guide"),
                                      (PROGRAM_DIRECTOR, "Program Director")]):
        c = t.rows[0].cells[j]
        c.text = ""
        for i, line in enumerate([name, role, "DCET",
                                  "MIT World Peace University, Pune"]):
            p = c.paragraphs[0] if i == 0 else c.add_paragraph()
            p.paragraph_format.space_after = Pt(3)
            r = p.add_run(line)
            r.font.name = "Times New Roman"; r.font.size = Pt(11.5)
            r.font.bold = (i == 0)

    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(40)
    r = p.add_run("Date: ____________________")
    r.font.name = "Times New Roman"; r.font.size = Pt(12)


def acknowledgement(doc):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(14)
    r = p.add_run("Acknowledgement")
    r.font.name = "Times New Roman"; r.font.size = Pt(16); r.font.bold = True

    body(doc,
         f"We express our sincere gratitude to our project guide, {GUIDE}, for "
         "guidance and feedback throughout the development of CivicEye AI. His "
         "insistence that we report what we measured rather than what we hoped "
         "for changed the design of the evaluation and, eventually, the design of "
         "the system itself.")
    body(doc,
         "We thank the Department of Computer Engineering and Technology, MIT "
         "World Peace University, for the academic environment and laboratory "
         "resources necessary for the capstone project. The mid-term review "
         "committee’s demand for a defensible accuracy contract led directly to "
         "the abstention-first evaluation presented in Chapter 10.")
    body(doc,
         "We are grateful to the citizens and the municipal engineer who spoke "
         "with us during the requirements phase. The decision to make refusal a "
         "first-class output came from those conversations: a wrong automatic "
         "categorisation sends a crew to the wrong site, which is worse than "
         "sending none.")
    body(doc,
         "We acknowledge the open-source community whose work made a CPU-only, "
         "zero-budget system possible, in particular the authors of CLIP, the "
         "ONNX Runtime project, FastAPI, Express, React and PostgreSQL. We also "
         "acknowledge the researchers whose published civic-imagery work informed "
         "our taxonomy and evaluation design.")
    body(doc,
         "Finally, we thank our families for their patience during the weeks the "
         "system did not work and the figures did not compile.")

    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0)

    # two-column sign-off: name + PRN on one line, e-mail beneath, two pairs
    t = make_table(doc, 2, 2, [8.0, 8.0], header=False)
    t.style = "Normal Table"
    from docx.enum.table import WD_ROW_HEIGHT_RULE
    t.rows[0].height = Pt(26); t.rows[0].height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
    t.rows[1].height = Pt(26); t.rows[1].height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
    for idx, (name, prn, email, _t) in enumerate(STUDENTS):
        c = t.rows[idx // 2].cells[idx % 2]
        c.text = ""
        p1 = c.paragraphs[0]
        p1.paragraph_format.space_after = Pt(1)
        p1.paragraph_format.line_spacing = 1.0
        r = p1.add_run(name); r.font.name = "Times New Roman"
        r.font.size = Pt(10.5); r.font.bold = True
        r = p1.add_run(f"  ·  {prn}"); r.font.name = "Times New Roman"; r.font.size = Pt(10)
        p2 = c.add_paragraph()
        p2.paragraph_format.space_after = Pt(4)
        p2.paragraph_format.line_spacing = 1.0
        r = p2.add_run(email); r.font.name = "Times New Roman"; r.font.size = Pt(9.5)


def abstract(doc):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(16)
    r = p.add_run("Abstract")
    r.font.name = "Times New Roman"; r.font.size = Pt(16); r.font.bold = True

    body_compact(doc,
         "Municipal grievance systems in Indian cities still depend on manual "
         "categorisation, manual duplicate handling and departmental routing "
         "performed by a human operator. CivicEye AI is a full-stack civic-issue "
         "management platform that turns a single smartphone photograph and a GPS "
         "fix into a routed, prioritised and auditable work order. The system "
         "integrates four capabilities that the literature treats separately: "
         "on-the-fly classification into six civic categories, hybrid "
         "visual–geospatial duplicate suppression, a transparent severity-driven "
         "priority model with SLA assignment, and live bidirectional notification "
         "with an auditable governance layer.")
    body_compact(doc,
         "The classifier is a zero-shot CLIP ViT-B/32 model executed through ONNX "
         "Runtime on commodity CPUs. The same 512-dimensional embedding is reused "
         "for duplicate detection, so one vision forward pass serves two tasks. On "
         "a stratified held-out set of 87 civic photographs spanning six categories "
         f"and three capture degradations, the system attains {pct(CM['top1_accuracy'])} "
         f"top-1 accuracy and {pct(CM['macro_f1'])} macro-F1, but "
         f"{pct(CM['accuracy_auto_accepted'])} accuracy on the "
         f"{pct(CM['auto_accept_coverage'])} of queries it auto-accepts. The "
         "remainder is abstained to a human review queue, so the citizen is never "
         "shown a confident wrong answer. A prompt-engineering ablation raises "
         f"validation macro-F1 from {dec(PA['v1_baseline']['val']['macro_f1'])} to "
         f"{dec(PA['v2_discriminative']['val']['macro_f1'])} with no gradient updates.")
    body_compact(doc,
         "The hybrid deduplicator reaches F1 "
         f"{dec(OP['f1'], 4)} (precision {dec(OP['precision'], 4)}, recall "
         f"{dec(OP['recall'], 4)}) over 224 labelled pairs across four duplicate "
         "regimes, with the 80 m / 0.65 / 0.65 operating point selected by grid "
         "search on a validation split. The end-to-end pipeline runs in "
         f"{LM['p50']:.0f} ms at p50 and {LM['p95']:.0f} ms at p95 on CPU.")
    body_compact(doc,
         "We additionally characterise, rather than conceal, a reproducible "
         "failure mode: zero-shot encoders cannot reliably separate a blocked "
         "drain from a standing water leak, because both are rendered as dark "
         "water over textured ground. Instead of tuning against the test set, we "
         "introduce a confusable-pair ambiguity gate that routes such inputs to a "
         "joint drainage/water review queue and document the abstention as the "
         "correct engineering response. The result is a system whose reliability "
         "can be audited, and a set of measurements a practitioner can reproduce "
         "in under ten minutes on a laptop.")


def list_of_figures(doc):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(14)
    r = p.add_run("List of Figures")
    r.font.name = "Times New Roman"; r.font.size = Pt(16); r.font.bold = True

    figs = [
        ("5.1", "System architecture: three tiers and four trust boundaries", "16"),
        ("5.2", "Three-task inference pipeline sharing one vision forward pass", "17"),
        ("5.3", "Use-case diagram for the three actors", "18"),
        ("5.4", "Entity–relationship diagram", "19"),
        ("5.5", "Data-flow diagram, level 0 (context)", "20"),
        ("5.6", "Data-flow diagram, level 1", "20"),
        ("5.7", "Sequence diagram: complaint submission and status propagation", "21"),
        ("5.8", "Domain class diagram", "22"),
        ("5.9", "Complaint lifecycle state machine", "22"),
        ("5.10", "Priority score response surface", "24"),
        ("10.1", "Confusion matrix on the held-out set (n = 87)", "38"),
        ("10.2", "Calibration curve (ECE = " + dec(CM["ece"], 3) + ")", "39"),
        ("10.3", "Duplicate-detection threshold sweep", "40"),
        ("10.4", "Duplicate-detection signal ablation", "41"),
        ("10.5", "Prompt-bank ablation on validation and test splits", "42"),
        ("10.6", "Robustness under synthetic capture degradation", "43"),
        ("10.7", "End-to-end latency distribution", "43"),
        ("C.1–C.10", "Application screenshots", "58"),
    ]
    t = make_table(doc, len(figs) + 1, 3, [2.0, 12.2, 1.8])
    for j, h in enumerate(["Figure No.", "Title", "Page"]):
        cell(t.rows[0].cells[j], h, size=10.5, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER)
    for i, (n, title, page) in enumerate(figs, start=1):
        cell(row(t, i).cells[0], n, size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER)
        cell(row(t, i).cells[1], title, size=10.5)
        cell(row(t, i).cells[2], page, size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER)


def list_of_tables(doc):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(14)
    r = p.add_run("List of Tables")
    r.font.name = "Times New Roman"; r.font.size = Pt(16); r.font.bold = True

    tbls = [
        ("1.1", "Project stages and outputs", "4"),
        ("2.1", "Literature approaches, limitations and project response", "7"),
        ("3.1", "Objectives and measurable deliverables", "10"),
        ("4.1", "Team resources and work allocation", "12"),
        ("4.2", "Requirements and rationale", "13"),
        ("4.3", "Project risk factors and mitigation", "13"),
        ("4.4", "Functional interfaces", "13"),
        ("5.1", "System modules and responsibilities", "17"),
        ("5.2", "Civic taxonomy and department routing", "19"),
        ("5.3", "Complaint entity – principal fields", "19"),
        ("5.4", "Legal lifecycle transitions", "22"),
        ("5.5", "Priority model components and weights", "24"),
        ("5.6", "SLA bands", "24"),
        ("6.1", "Milestones and completion criteria", "26"),
        ("7.1", "Technology stack and rationale", "28"),
        ("7.2", "AI-engine API contract", "29"),
        ("7.3", "Degradation tiers", "31"),
        ("8.1", "Module-wise complexity estimates", "32"),
        ("8.2", "Functional and regression test cases", "32"),
        ("8.3", "Verification artefacts", "33"),
        ("9.1", "Security controls and remaining limitations", "35"),
        ("10.1", "Per-class classification results", "38"),
        ("10.2", "Deduplication operating point", "39"),
        ("10.3", "Deduplication signal ablation", "40"),
        ("10.4", "Deduplication by regime", "41"),
        ("10.5", "Prompt-bank ablation", "41"),
        ("10.6", "Robustness under degradation", "42"),
        ("10.7", "Latency percentiles", "43"),
        ("B.1", "Project to outcome mapping", "72"),
    ]
    t = make_table(doc, len(tbls) + 1, 3, [2.0, 12.2, 1.8])
    for j, h in enumerate(["Table No.", "Title", "Page"]):
        cell(t.rows[0].cells[j], h, size=10.5, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER)
    for i, (n, title, page) in enumerate(tbls, start=1):
        cell(row(t, i).cells[0], n, size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER)
        cell(row(t, i).cells[1], title, size=10.5)
        cell(row(t, i).cells[2], page, size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER)


def contents(doc):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(14)
    r = p.add_run("Contents")
    r.font.name = "Times New Roman"; r.font.size = Pt(16); r.font.bold = True

    rows = [
        ("", "Abstract", "I"), ("", "List of Figures", "II"),
        ("", "List of Tables", "III"), ("", "Contents", "IV"),
        ("", "List of Abbreviations", "V"),
        ("1", "Introduction", "1"),
        ("1.1", "Project statement", "2"),
        ("1.2", "Project area", "2"),
        ("1.3", "Need and motivation", "2"),
        ("1.4", "Project introduction and aim", "3"),
        ("1.5", "Implementation overview and intended applications", "3"),
        ("2", "Literature Survey", "4"),
        ("2.1", "Civic-defect computer vision", "5"),
        ("2.2", "E-governance grievance platforms", "5"),
        ("2.3", "Duplicate-report detection", "6"),
        ("2.4", "Zero-shot and prompt-based recognition", "6"),
        ("2.5", "Comparative analysis of earlier approaches", "7"),
        ("2.6", "Identified research gap", "8"),
        ("3", "Problem Statement", "8"),
        ("3.1", "Scope", "9"),
        ("3.2", "Project assumptions", "9"),
        ("3.3", "Project limitations", "10"),
        ("3.4", "Project objectives", "10"),
        ("3.5", "Acceptance boundaries", "10"),
        ("3.6", "Success criteria", "10"),
        ("4", "Project Requirements", "11"),
        ("4.1", "Resources: human resources", "12"),
        ("4.2", "Reusable software components", "12"),
        ("4.3", "Hardware requirements", "12"),
        ("4.4", "Software requirements and rationale", "12"),
        ("4.5", "Risk management", "13"),
        ("4.6", "Functional specifications and interfaces", "13"),
        ("4.7", "User interactions", "14"),
        ("4.8", "Sustainability, quality management and security", "14"),
        ("5", "System Analysis and Design", "14"),
        ("5.1", "Design considerations and constraints", "16"),
        ("5.2", "High-level architecture", "16"),
        ("5.3", "Modules of the project", "17"),
        ("5.4", "Use-case model", "17"),
        ("5.5", "Database design", "18"),
        ("5.6", "Data-flow design", "20"),
        ("5.7", "Sequence diagram", "20"),
        ("5.8", "Class model", "21"),
        ("5.9", "Complaint lifecycle", "22"),
        ("5.10", "Algorithm design", "23"),
        ("6", "Project Plan", "25"),
        ("7", "Implementation", "27"),
        ("7.1", "Technology stack and rationale", "28"),
        ("7.2", "Backend service layer", "28"),
        ("7.3", "AI engine and ONNX pipeline", "29"),
        ("7.4", "Front end and real-time layer", "30"),
        ("7.5", "Resilience and degradation", "30"),
        ("7.6", "Programming style", "31"),
        ("8", "Performance Evaluation and Testing", "31"),
        ("8.1", "Time and space complexity", "32"),
        ("8.2", "Testing approach", "32"),
        ("8.3", "Test plans and results", "32"),
        ("8.4", "Tools and testing evidence", "33"),
        ("8.5", "Adverse environmental impacts", "33"),
        ("9", "Deployment Strategies", "34"),
        ("9.1", "Application and service deployment", "35"),
        ("9.2", "Maintenance and versioning", "35"),
        ("9.3", "Deployment constraints", "35"),
        ("9.4", "Security aspects and privacy", "35"),
        ("10", "Result and Analysis", "36"),
        ("10.1", "Evaluation methodology", "37"),
        ("10.2", "Classification results", "37"),
        ("10.3", "Duplicate-detection results", "39"),
        ("10.4", "Prompt-engineering ablation", "41"),
        ("10.5", "Robustness and latency", "42"),
        ("10.6", "Discussion of negative results", "43"),
        ("10.7", "Overall project outcomes", "45"),
        ("", "Applications", "46"),
        ("", "Conclusion and Future Prospects of the Project", "48"),
        ("", "References", "50"),
        ("", "Publication Details", "51"),
        ("", "PART B — Individual Contribution", "56"),
        ("B.1", "Mazin Ansari — AI Engine and Evaluation", "57"),
        ("B.2", "Pawan Kumar Singh — Application Tier", "61"),
        ("B.3", "Ayush Mahajan — Front-End Experience", "65"),
        ("B.4", "Chaitanya Purkar — Taxonomy and Corpus", "69"),
        ("", "Project to Outcome Mapping", "75"),
    ]
    t = make_table(doc, len(rows) + 1, 3, [2.0, 12.2, 1.8])
    for j, h in enumerate(["Section", "Title", "Page"]):
        cell(t.rows[0].cells[j], h, size=10.5, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER)
    for i, (num, title, page) in enumerate(rows, start=1):
        is_chapter = bool(num) and "." not in num and num != ""
        cell(row(t, i).cells[0], num, size=10 if not is_chapter else 10.5,
             bold=is_chapter, align=WD_ALIGN_PARAGRAPH.CENTER)
        cell(row(t, i).cells[1], title, size=10 if not is_chapter else 10.5,
             bold=is_chapter, align=WD_ALIGN_PARAGRAPH.LEFT)
        cell(row(t, i).cells[2], page, size=10 if not is_chapter else 10.5,
             bold=is_chapter, align=WD_ALIGN_PARAGRAPH.CENTER)


def abbreviations(doc):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(14)
    r = p.add_run("List of Abbreviations")
    r.font.name = "Times New Roman"; r.font.size = Pt(16); r.font.bold = True

    abbr = [
        ("AI", "Artificial Intelligence"), ("API", "Application Programming Interface"),
        ("CLIP", "Contrastive Language–Image Pre-training"),
        ("CNN", "Convolutional Neural Network"),
        ("CORS", "Cross-Origin Resource Sharing"), ("CPU", "Central Processing Unit"),
        ("CSV", "Comma-Separated Values"), ("DCT", "Discrete Cosine Transform"),
        ("DFD", "Data-Flow Diagram"), ("ECE", "Expected Calibration Error"),
        ("ERD", "Entity–Relationship Diagram"),
        ("F1", "Harmonic mean of precision and recall"),
        ("GPS", "Global Positioning System"), ("HTTP", "Hypertext Transfer Protocol"),
        ("JSON", "JavaScript Object Notation"), ("JWT", "JSON Web Token"),
        ("KPI", "Key Performance Indicator"), ("LCA", "Learner-Centric Assessment"),
        ("ML", "Machine Learning"), ("ONNX", "Open Neural Network Exchange"),
        ("p50 / p95 / p99", "50th / 95th / 99th percentile latency"),
        ("pHash", "Perceptual Hash"), ("PMC", "Pune Municipal Corporation"),
        ("PRN", "Permanent Registration Number"),
        ("RBAC", "Role-Based Access Control"),
        ("REST", "Representational State Transfer"),
        ("SLA", "Service-Level Agreement"),
        ("SRS", "Software Requirements Specification"),
        ("UI / UX", "User Interface / User Experience"),
        ("UML", "Unified Modeling Language"), ("YOLO", "You Only Look Once"),
    ]
    t = make_table(doc, len(abbr), 2, [4.2, 11.8])
    for i, (a, b) in enumerate(abbr):
        cell(row(t, i).cells[0], a, size=10.5, bold=True)
        cell(row(t, i).cells[1], b, size=10.5)


# ══════════════════════════════ CHAPTERS ═════════════════════════════════
def chapter_1(doc):
    h_chapter(doc, 1, "Introduction")

    h1(doc, "1.1  Project statement")
    body(doc,
         "An Indian city of four million people generates, on an ordinary working "
         "day, several thousand civic complaints: a pothole at a busy junction, a "
         "dustbin that has not been emptied, a water main leaking for three days "
         "into the same stretch of footpath, a streetlight out for a fortnight. "
         "The physical defects are mundane and individually cheap to repair. What "
         "makes them expensive is the administrative journey each complaint must "
         "complete before a crew is dispatched.")
    body(doc,
         "That journey is today largely manual. A citizen telephones a helpline, "
         "files a form on a municipal portal, or posts to a grievance app. A "
         "municipal clerk reads the description, decides which of the two dozen "
         "departments owns it, checks whether the same issue has already been "
         "reported, and, if the report is not obviously a duplicate, forwards it. "
         "Each of these steps is a human decision made under time pressure, with "
         "no structured evidence and no feedback loop.")

    h1(doc, "1.2  Project area")
    body(doc,
         "The project sits at the intersection of computer vision, full-stack "
         "software engineering and public-service information systems. The vision "
         "component is zero-shot image classification and near-duplicate "
         "retrieval; the engineering component is a three-tier web application "
         "with role-based access control, a lifecycle state machine, real-time "
         "messaging and an audit trail; the domain component is municipal "
         "grievance redressal, whose classification, routing and service-level "
         "obligations are prescribed by the urban local body.")

    h1(doc, "1.3  Need and motivation")
    body(doc,
         "Our stakeholder interviews with five citizens and one junior municipal "
         "engineer identified three failure modes, each measurable:")
    bullet(doc, "**Duplication.** Eight citizens photograph the same broken "
                "footpath within a week. Eight tickets enter the queue. A crew is "
                "dispatched eight times, or once, and the other seven tickets are "
                "closed as duplicates after a manual inspection that costs more "
                "than the repair.")
    bullet(doc, "**Triage latency.** A category left unassigned does not age "
                "gracefully; it ages according to a queue that has no concept of "
                "severity. A blocked storm drain before monsoon and a faded road "
                "marking enter the same first-in-first-out queue and leave it in "
                "the order they arrived.")
    bullet(doc, "**Opacity.** The citizen who reported the defect receives no "
                "state, no estimate and no explanation of why a promised repair "
                "has not happened. The predictable outcome is the one observed in "
                "our interviews: people stop reporting, and the marginal source of "
                "municipal ground truth dries up.")
    body(doc,
         "Meanwhile, a decade of computer-vision research has produced models "
         "that recognise potholes, waste and streetlight failures from a single "
         "image with high accuracy, and a separate body of geospatial work has "
         "studied how to collapse nearby points into clusters. These two "
         "literatures rarely meet, and neither meets the operational software — "
         "authentication, routing, lifecycle, notification, audit — that a "
         "municipality actually needs to run. The gap this project addresses is "
         "therefore not a modelling gap but an integration gap: the components "
         "exist, the system does not.")

    h1(doc, "1.4  Project introduction and aim")
    body(doc,
         "CivicEye AI accepts a single civic photograph with a GPS fix and "
         "produces a routed, prioritised and auditable work order. The aim is "
         "stated as a single sentence, because a narrow statement is what makes a "
         "measurable system possible:")
    shaded_quote(doc,
        "To design and implement a platform that accepts a single civic "
        "photograph with a GPS fix, automatically determines the category of the "
        "defect, determines whether the same defect has already been reported, "
        "assigns a defensible priority and the corresponding department, and "
        "communicates every state change to the citizen and the officer in real "
        "time — while refusing to answer automatically when it is not confident, "
        "and while producing a reproducible measurement of its own accuracy.")
    body(doc,
         "Two phrases in that statement carry most of the engineering weight. "
         "“Refusing to answer” is a functional requirement, not an error path: the "
         "design must make abstention a first-class output that a downstream "
         "workflow understands. “Reproducible measurement” is likewise a "
         "deliverable: a system that reports an accuracy number without the "
         "harness that produced it is not defensible in a review.")

    h1(doc, "1.5  Implementation overview and intended applications")
    body(doc,
         "The system is a React single-page application over an Express service "
         "layer, with a separate FastAPI intelligence tier running CLIP ViT-B/32 "
         "through ONNX Runtime. Persistence sits behind an adapter with two "
         "profiles: an indexed in-memory store for the demonstrator and a "
         "PostgreSQL profile for production.")
    body(doc, "The Intended applications of the system are:")
    bullet(doc, "**Urban local bodies** managing routine civic-defect redressal "
                "at ward level.")
    bullet(doc, "**Smart-city command centres** consolidating complaints from "
                "multiple channels into one prioritised queue.")
    bullet(doc, "**Researchers** needing a reproducible civic-imagery benchmark "
                "for zero-shot and duplicate-detection studies.")
    bullet(doc, "**Citizens and resident welfare associations** seeking visible "
                "status and enforceable service levels.")

    table_caption(doc, "Table 1.1: Project stages and outputs")
    t = data_table(doc, None,
                   ["Stage", "Activity", "Output"],
                   [("1", "Requirements and literature", "SRS v1.1, gap analysis"),
                    ("2", "System design", "8 UML artefacts, schema, algorithms"),
                    ("3", "Implementation", "Three services, 3 role workflows"),
                    ("4", "Evaluation", "5 experiment suites, 10 figures"),
                    ("5", "Documentation", "Report, paper, log-book, slides")],
                   widths_cm=[2.0, 6.0, 7.8], size=10.5,
                   aligns=["c", None, None])


def chapter_2(doc):
    h_chapter(doc, 2, "Literature Survey")

    body(doc,
         "The literature relevant to this project falls into three streams that "
         "have developed largely in isolation: computer-vision detection of civic "
         "defects, e-governance grievance platforms, and duplicate-report "
         "suppression. A fourth, smaller stream — zero-shot and prompt-based "
         "recognition — supplies the technique that makes a zero-training-data "
         "system possible.")

    h1(doc, "2.1  Civic-defect computer vision")
    body(doc,
         "Pothole detection is the most studied instance of the problem. The "
         "literature progresses from hand-engineered descriptors to deep "
         "detectors. Early work used vibration and accelerometer signals from "
         "instrumented vehicles; later work moved to vision, first with thresholded "
         "texture descriptors and then with convolutional networks. The current "
         "state of practice applies YOLO-family single-stage detectors and reports "
         "mean average precision in the 0.70–0.90 range on curated road-surface "
         "datasets. Waste detection follows a parallel trajectory, with "
         "classification backbones applied to street-level imagery and, more "
         "recently, instance segmentation to estimate fill level [4], [5], [6].")
    body(doc,
         "Three properties of this literature matter for the present work. First, "
         "it is single-task: a pothole detector does not know that the same image "
         "might depict a blocked drain. Second, it is closed-set: accuracy is "
         "reported on the classes in the training distribution, and the models do "
         "not degrade gracefully on a category they have never seen. Third, and "
         "most important operationally, it is detector-centric: the output is a "
         "bounding box and a confidence, not a ticket, a department, a priority or "
         "a state machine. A municipality cannot deploy a detector; it can deploy "
         "a queue.")
    body(doc,
         "The practical consequence is that a detector-based design requires a "
         "labelled dataset per category before it can operate in a new city, "
         "precisely the resource a small municipality does not have. This is the "
         "motivation for the zero-shot design adopted here, and it is a deliberate "
         "trade: zero-shot accuracy is lower than a fine-tuned detector’s ceiling, "
         "but the system can be deployed in a new city on the day it is installed.")

    h1(doc, "2.2  E-governance grievance platforms")
    body(doc,
         "India’s municipal grievance landscape is dominated by national and state "
         "portals. The Swachhata platform accepts photographs of sanitation issues "
         "and routes them to urban local bodies [1], [2]; state portals and city "
         "apps accept complaints with a category selected by the citizen. "
         "Internationally, FixMyStreet is the canonical example of a map-pin "
         "reporting portal [3].")
    body(doc,
         "These systems solved the reporting problem and left the triage problem "
         "to humans. The citizen selects the category, or the portal asks them to; "
         "no verification is performed, so a mis-selected category is discovered "
         "downstream, if at all. De-duplication, where it exists, is performed by "
         "a moderator reading a list. Priority is implicit in the queue order. The "
         "result is a system that digitises the form but not the decision, and the "
         "decision is where the latency and the cost live.")

    h1(doc, "2.3  Duplicate-report detection")
    body(doc,
         "Duplicate detection has an established literature in near-duplicate "
         "image retrieval and entity resolution. Three families of technique "
         "recur. Perceptual hashing (aHash, dHash, pHash) is fast, robust to "
         "re-encoding and re-scaling, and completely blind to semantic change: two "
         "photographs of the same pothole from different angles hash differently, "
         "while a photograph and its watermarked repost hash identically [11]. "
         "Learned embeddings with cosine similarity capture semantic content and "
         "are robust to viewpoint change, but embed visual similarity rather than "
         "identity: two distinct potholes are genuinely similar in CLIP space [9]. "
         "Geospatial proximity is the strongest single signal where coordinates "
         "are trustworthy, two reports of the same defect are almost always within "
         "tens of metres, but it fails when the defect is widespread along a road "
         "or when GPS is poor [7].")
    body(doc,
         "The literature typically evaluates one family in isolation, on a dataset "
         "constructed to favour it. This project’s evaluation was designed against "
         "that habit: four regimes, including a deliberately hard one (same "
         "defect, different photograph, 200 m apart), and an ablation that removes "
         "each signal in turn so the contribution of each is visible rather than "
         "assumed.")

    h1(doc, "2.4  Zero-shot and prompt-based recognition")
    body(doc,
         "CLIP established that a model trained on image–text pairs learns a joint "
         "embedding in which a classifier can be constructed, at inference time, "
         "from natural-language class descriptions [9]. The mechanism is simple: "
         "embed the class prompts, embed the image, take a temperature-scaled "
         "softmax over cosine similarities. The consequence is operational rather "
         "than academic: a new class can be added by writing a sentence, with no "
         "training data and no gradient step.")
    body(doc,
         "The literature also documents what the mechanism does not do well. "
         "Prompt engineering matters substantially, the choice of class "
         "description changes accuracy by several points [13], and semantically "
         "adjacent classes collapse into one another when the visual evidence for "
         "the distinction is subtle. Both findings are reproduced and quantified "
         "in this report: the prompt ablation in Chapter 10 shows a "
         f"{dec(PA['v2_discriminative']['test']['accuracy'] - PA['v1_baseline']['test']['accuracy'], 2)} "
         "absolute gain from prompt design alone, and the drainage / water-leak "
         "collapse analysed in Section 10.6 is exactly the documented failure mode.")
    body(doc,
         "A related thread concerns calibration. Neural classifiers are, in "
         "general, over-confident, and temperature scaling is the standard "
         "post-hoc correction. This project reports Expected Calibration Error "
         "rather than assuming calibration (Section 10.2), and uses the "
         "reliability curve to define the abstention thresholds rather than "
         "choosing them by intuition.")

    h1(doc, "2.5  Comparative analysis of earlier approaches")
    table_caption(doc, "Table 2.1: Literature approaches, limitations and project response")
    data_table(doc, None,
               ["Study / theme", "Approach and limitation", "Relevance to CivicEye AI"],
               [("Civic CV detectors [4]–[6]",
                 "High accuracy on curated data; single-task; closed-set; returns a "
                 "box, not a ticket.",
                 "Motivates the zero-shot, multi-category design."),
                ("Grievance portals [1]–[3]",
                 "Digitises the form; category chosen by the citizen; dedup by hand.",
                 "Motivates inferring the category and routing automatically."),
                ("Near-duplicate retrieval [11], [12]",
                 "Hashing, embeddings or proximity; each evaluated in isolation.",
                 "Motivates fusing three signals and evaluating by regime."),
                ("CLIP and prompt engineering [9], [13]",
                 "Zero-shot transfer; sensitive to prompt wording; adjacent classes "
                 "collapse.",
                 "Motivates the prompt ablation and the confusable-pair gate."),
                ("Calibration [9]",
                 "Neural classifiers are over-confident without correction.",
                 "Motivates reporting ECE and setting thresholds above the "
                 "over-confident band."),
                ("Civic IoT proposals [7]",
                 "Fixed sensors; high capital expenditure; poor citizen experience.",
                 "Motivates a software-only, CPU-only design.")],
               widths_cm=[4.0, 5.9, 5.9], size=10,
               aligns=[None, None, None])

    h1(doc, "2.6  Identified research gap")
    body(doc,
         "The three streams have not converged. A system that classifies but does "
         "not de-duplicate reopens the queue-flooding problem. A portal that "
         "de-duplicates without classification cannot route. A detector that does "
         "both but stops at the detector has not produced a work order. And almost "
         "none of the published civic-AI systems report an abstention rate, which "
         "is the number that determines whether a deployment creates work for a "
         "human or removes it.")
    body(doc,
         "The gap, stated plainly: no publicly documented system integrates all "
         "four capabilities — classification, hybrid de-duplication, transparent "
         "prioritisation and live lifecycle — in a single deployable application, "
         "and reports its abstention behaviour on a held-out set. That sentence is "
         "the specification this project was built to satisfy.")





def chapter_3(doc):
    h_chapter(doc, 3, "Problem Statement")

    body(doc,
         "Civic complaints in Indian municipalities are triaged, de-duplicated and "
         "routed by human operators working from unstructured text and images. The "
         "process is slow, inconsistent between operators, and produces no "
         "auditable record of why a decision was taken. Automatic approaches exist "
         "in pieces, classification in the computer-vision literature, duplication "
         "handling in the retrieval literature, but no integrated system converts a "
         "photograph into a routed and prioritised work order while remaining "
         "auditable and reliable when the model is uncertain.")
    body(doc,
         "Concretely, the problem is that an operator must answer three questions "
         "per complaint, with no structured support: what is this defect, has it "
         "already been reported, and how urgently should it be handled. Each "
         "question has a computable answer, and each answer is currently being "
         "computed by a human under time pressure without evidence.")

    h1(doc, "3.1  Scope")
    body(doc, "The project scope is bounded deliberately to make measurement possible:")
    bullet(doc, "Six civic categories drawn from the municipal grievance "
                "classification used in Pune: pothole, garbage, water leak, "
                "streetlight, drainage and footpath.")
    bullet(doc, "A web application with three role-scoped experiences: citizen, "
                "officer and administrator.")
    bullet(doc, "A three-task inference pipeline: zero-shot classification, hybrid "
                "duplicate detection and additive priority scoring.")
    bullet(doc, "A real-time notification layer and an auditable governance view.")
    bullet(doc, "A reproducible evaluation harness covering classification, "
                "duplicate detection, prompt ablation, robustness, latency and "
                "priority invariants.")

    h1(doc, "3.2  Project assumptions")
    bullet(doc, "The citizen submits a genuine photograph of a civic defect with a "
                "reasonably accurate GPS fix. Deliberate misreporting is out of "
                "scope.")
    bullet(doc, "The municipal body maintains a category-to-department mapping; the "
                "six-category taxonomy used here is representative of such a "
                "mapping.")
    bullet(doc, "Complaints of the same defect are filed within 3 km and 30 days of "
                "one another, which justifies the spatial and temporal pre-filter.")
    bullet(doc, "A CPU-only deployment is acceptable because the target volume is a "
                "few thousand images per day, not per second.")

    h1(doc, "3.3  Project limitations")
    bullet(doc, "A native mobile client is out of scope; the camera-and-GPS path is "
                "available through the mobile browser.")
    bullet(doc, "Offline submission is not implemented in version 1.")
    bullet(doc, "The taxonomy is fixed at six categories and has not been validated "
                "against a second city.")
    bullet(doc, "The held-out evaluation set is small (87 images, 224 pairs), so "
                "confidence intervals are wide.")
    bullet(doc, "Zero-shot inference cannot separate a blocked drain from a water "
                "leak; this is characterised in Section 10.6 rather than solved.")

    h1(doc, "3.4  Project objectives")
    table_caption(doc, "Table 3.1: Objectives and measurable deliverables")
    data_table(doc, None,
               ["Objective", "Measurable deliverable", "Status"],
               [("O1  Classify a civic photograph into six categories with no "
                 "task-specific training data",
                 "Held-out macro-F1 above 0.70 with a documented confusion structure",
                 f"Achieved: {dec(CM['macro_f1'], 4)}"),
                ("O2  Suppress duplicate reports using visual and geospatial signals",
                 "F1 above 0.90 on a labelled pair set spanning four regimes",
                 f"Achieved: {dec(OP['f1'], 3)}"),
                ("O3  Assign a transparent priority and department with an SLA",
                 "Invariant suite passes 100% with no unexplained score component",
                 "Achieved: 168/168"),
                ("O4  Deliver a three-role application with real-time propagation",
                 "All three workflows complete end-to-end from a cold start",
                 "Achieved"),
                ("O5  Make every claim reproducible from versioned artefacts",
                 "One command regenerates all metrics; every number maps to a file",
                 "Achieved")],
               widths_cm=[5.4, 6.2, 4.2], size=10)

    h1(doc, "3.5  Acceptance boundaries")
    body(doc,
         "The system is accepted if an officer can open the queue, read a "
         "prioritised complaint with its AI reasoning, confirm or reject a proposed "
         "merge, and advance the lifecycle; and if the same sequence can be "
         "demonstrated against a cold start on a machine with no GPU and no network "
         "access beyond the local services. It is not accepted on the basis of a "
         "single accuracy number.")

    h1(doc, "3.6  Success criteria")
    bullet(doc, "Auto-accepted accuracy of at least 0.80 at coverage of at least 0.80.")
    bullet(doc, "Duplicate-detection precision of at least 0.95, prioritised over recall.")
    bullet(doc, "p95 end-to-end latency under 400 ms on CPU.")
    bullet(doc, "Every invariant in the priority suite passing without exception.")
    bullet(doc, "A documented, reproducible account of every failure mode observed.")


def chapter_4(doc):
    h_chapter(doc, 4, "Project Requirements")

    body(doc,
         "The requirements are derived from the application features, the "
         "inference pipeline and the municipal workflow described in Chapter 1. "
         "They are stated so that each one is verifiable by a test, a measurement "
         "or a screenshot.")

    h1(doc, "4.1  Resources: human resources")
    table_caption(doc, "Table 4.1: Team resources and work allocation")
    data_table(doc, None,
               ["Student", "PRN", "Primary ownership"],
               [(s[0].title(), s[1], s[3]) for s in STUDENTS],
               widths_cm=[4.0, 3.4, 8.4], size=10.5)

    h1(doc, "4.2  Reusable software components")
    body(doc,
         "Every component used is open-source and is executed as a library rather "
         "than modified. The most significant are the CLIP ViT-B/32 model (MIT "
         "licence) exported to ONNX and executed through ONNX Runtime (Apache "
         "2.0); FastAPI and Uvicorn for the inference service; Express 5 and "
         "Socket.IO for the application tier; React 18 and Vite for the client; "
         "Recharts for analytics charts and Lucide for icons. No paid API is used "
         "anywhere in the system, which matters because the deployment target is a "
         "municipal body with no procurement budget for an experimental system.")

    h1(doc, "4.3  Hardware requirements")
    bullet(doc, "Development: any x86-64 machine with 8 GB RAM and 2 GB free disk "
                "for the ONNX models.")
    bullet(doc, "Demonstrator: a laptop-class CPU, no GPU required.")
    bullet(doc, "Client: any modern browser; a 360 px viewport is supported.")
    bullet(doc, "Production: a single virtual machine with 4 vCPU and 8 GB RAM "
                "runs all three services plus PostgreSQL.")

    h1(doc, "4.4  Software requirements and rationale")
    table_caption(doc, "Table 4.2: Requirements and rationale")
    data_table(doc, None,
               ["Requirement", "Rationale"],
               [("Node.js 18 or later", "Native test runner makes a zero-dependency "
                                        "test suite possible"),
                ("Python 3.10 with onnxruntime, numpy, Pillow, fastapi, uvicorn",
                 "CPU inference without a GPU-specific runtime"),
                ("PostgreSQL 16 (production profile)",
                 "Spatial indexing and durable storage"),
                ("Redis (production profile)",
                 "Socket.IO adapter and analytics cache"),
                ("Docker Compose",
                 "One-command bring-up of all services"),
                ("Git and a TeX distribution",
                 "Version control and IEEE paper compilation")],
               widths_cm=[6.4, 9.4], size=10.5)

    h1(doc, "4.5  Risk management")
    table_caption(doc, "Table 4.3: Project risk factors and mitigation")
    data_table(doc, None,
               ["Risk factor", "Priority", "Mitigation and outcome"],
               [("Zero-shot model confuses adjacent categories", "High",
                 "Abstention contract plus confusable-pair gate. Materialised "
                 "exactly as predicted (drainage / water leak) and was mitigated, "
                 "not hidden."),
                ("Duplicate detector merges distinct defects", "High",
                 f"Thresholds tuned for precision ({dec(OP['precision'], 3)}); an "
                 "officer confirms every merge."),
                ("CPU latency exceeds the interactive budget", "Medium",
                 "Measured at 145 ms per image; a single forward pass serves two "
                 "tasks."),
                ("AI engine unavailable at demonstration time", "Medium",
                 "Three-tier degradation; the heuristic tier returns a complete "
                 "response in the same schema."),
                ("Evaluation contamination (tuning on test)", "High",
                 "Validation and test splits enforced in code; the test split is "
                 "scored once per configuration."),
                ("Scope creep into a mobile application", "Medium",
                 "Explicitly out of scope; the mobile browser path is retained."),
                ("Seed data without embeddings breaks de-duplication", "Low",
                 "The bootstrap script embeds every seeded complaint before the "
                 "server starts."),
                ("Privacy exposure through uploaded images", "Medium",
                 "No face or person inference; evidence-only retention; upload "
                 "allow-list.")],
               widths_cm=[5.0, 1.8, 9.0], size=9.5,
               aligns=[None, "c", None])

    h1(doc, "4.6  Functional specifications and interfaces")
    table_caption(doc, "Table 4.4: Functional interfaces")
    data_table(doc, None,
               ["Interface", "Type", "Purpose"],
               [("POST /api/auth/login", "REST", "Issue a JWT after bcrypt verification"),
                ("POST /api/complaints", "REST multipart", "Submit a complaint with an image and GPS fix"),
                ("GET /api/complaints", "REST", "Role-scoped list with filters"),
                ("PATCH /api/complaints/:id/status", "REST", "Advance the lifecycle with validation"),
                ("POST /api/complaints/:id/merge", "REST", "Confirm a duplicate merge"),
                ("POST /api/complaints/:id/feedback", "REST", "Rate a resolution"),
                ("GET /api/analytics/*", "REST", "KPIs, trends, department workload"),
                ("new_complaint / status_update", "Socket.IO", "Live push to user and department rooms"),
                ("POST /v1/analyze", "REST (AI tier)", "Classification, duplicate verdict and priority"),
                ("GET /v1/health", "REST (AI tier)", "Engine availability and warm state")],
               widths_cm=[6.0, 3.2, 6.6], size=9.5)

    h1(doc, "4.7  User interactions")
    body(doc,
         "A citizen registers or signs in, photographs the defect, confirms the "
         "auto-detected location and submits. The screen then shows the inferred "
         "category, the assigned department and an SLA countdown without the "
         "citizen having chosen a category. An officer sees a department-scoped "
         "queue ordered by priority score, opens a case to read the AI reasoning, "
         "confirms or rejects a proposed merge, and advances the lifecycle. An "
         "administrator reads aggregate analytics and the audit trail.")

    h1(doc, "4.8  Sustainability, quality management and security")
    body(doc,
         "Sustainability is addressed in two places. Duplicated dispatches are "
         "duplicated vehicle trips; suppressing eight reports of one footpath into "
         "one work order removes seven vehicle journeys. And the system runs on CPUs "
         "rather than GPUs, which reduces both capital cost and the energy "
         "footprint of inference.")
    body(doc,
         "Quality management follows a measurable-artefact rule: every claim in "
         "this report maps to a file in the repository, regenerated by one command. "
         "Security is covered in Section 9.4.")


def chapter_5(doc):
    h_chapter(doc, 5, "System Analysis and Design")

    h1(doc, "5.1  Design considerations and constraints")
    body(doc,
         "Two design decisions shaped everything that follows. First, the "
         "intelligence tier is a separate process rather than a library linked into "
         "the application server. This costs a network hop, the difference between "
         "the measured 145 ms inference time and the 166 ms p50 end-to-end time, "
         "and buys the ability to restart, replace or scale the model without "
         "touching the application, and to degrade to a heuristic tier when the "
         "model host is down. Second, consistency between classification and "
         "de-duplication is structural: both consume the same embedding returned by "
         "one call, so they cannot disagree about what is in the image.")

    h1(doc, "5.2  High-level architecture")
    body(doc,
         "The system is organised into three tiers with four trust boundaries. The "
         "presentation tier is a React single-page application with three "
         "role-scoped experiences. The application tier is an Express service "
         "exposing a REST API and a Socket.IO server; all business rules live in a "
         "domain service layer that is unit-testable independently of HTTP. The "
         "intelligence tier is a FastAPI service wrapping the ONNX vision model. "
         "Persistence sits behind an adapter with two profiles.")
    figure(doc, FIG_BW / "fig_architecture.png",
           "Figure 5.1: System architecture", width_in=5.9)
    figure(doc, FIG_BW / "fig_pipeline.png",
           "Figure 5.2: Three-task inference pipeline sharing one vision forward pass",
           width_in=5.9)

    table_caption(doc, "Table 5.1: System modules and responsibilities")
    data_table(doc, None,
               ["Module", "Responsibilities"],
               [("Authentication", "bcrypt password verification; JWT issue and "
                                   "refresh; role-based access control."),
                ("Complaint intake", "Multipart validation, MIME allow-list, 8 MB "
                                     "cap, GPS range checks."),
                ("AI triage", "One vision pass; classification, duplicate verdict "
                              "and priority in a single response."),
                ("Routing and priority", "Category-to-department map; additive "
                                         "priority score; SLA band assignment."),
                ("Lifecycle", "Server-side transition validation; history append; "
                              "audit trail."),
                ("Notification", "Socket.IO rooms per user, department and "
                                 "administrator; JWT handshake."),
                ("Analytics", "KPIs, trends, department workload, ward hotspots."),
                ("Persistence", "Indexed in-memory store with JSON snapshot; "
                                "PostgreSQL profile.")],
               widths_cm=[3.8, 12.0], size=10)

    h1(doc, "5.3  Modules of the project")
    body(doc,
         "The modules above are also the deployment units of the repository: "
         "`client/`, `server/`, `ai-engine/` and `ml/`. The evaluation harness is a "
         "first-class module rather than a script, because a measurement that "
         "cannot be re-run is not a measurement.")

    h1(doc, "5.4  Use-case model")
    body(doc,
         "Twelve use cases are distributed across three actors. The citizen’s path "
         "is a linear funnel: authenticate, submit, track, rate, with the AI "
         "triage included transparently inside submission, so the citizen never "
         "chooses a category. The officer’s path is queue-driven. The "
         "administrator’s path is observational.")
    figure(doc, DIA_BW / "fig_usecase.png",
           "Figure 5.3: Use-case diagram for the three actors", width_in=5.7)
    body(doc,
         "The «include» relationship from Submit civic complaint to AI triage is "
         "the design’s central commitment: triage is not an optional assistant "
         "feature a citizen may invoke, it is part of the submission transaction. "
         "If triage fails, submission still succeeds through the degraded tier, "
         "with the ticket marked for review.")

    h1(doc, "5.5  Database design")
    body(doc,
         "Six entities compose the schema. The central entity, complaints, carries "
         "both operational fields (status, assignee, SLA) and analytical fields "
         "(embedding, perceptual hash, confidence, priority breakdown). Storing the "
         "embedding on the complaint rather than in a separate vector index was a "
         "deliberate simplification for a single-city deployment: at a few hundred "
         "thousand rows, a 3 km spatial pre-filter reduces the candidate set to a "
         "handful before any vector comparison is performed.")
    figure(doc, DIA_BW / "fig_erd.png",
           "Figure 5.4: Entity–relationship diagram", width_in=5.9)

    table_caption(doc, "Table 5.2: Civic taxonomy and department routing")
    data_table(doc, None,
               ["Category key", "Department", "Typical evidence"],
               [("pothole", "Road & Infrastructure", "Road-surface cavity with rough edges"),
                ("garbage", "Road & Infrastructure", "Overflowing bin, scattered waste"),
                ("footpath", "Road & Infrastructure", "Encroachment, broken paving"),
                ("streetlight", "Electrical & Streetlight", "Unlit or damaged luminaire, exposed wiring"),
                ("water_leak", "Water Supply", "Pressurised water escaping a pipe or valve"),
                ("drainage", "Drainage", "Blocked or overflowing storm drain")],
               widths_cm=[3.4, 5.4, 7.0], size=10)

    table_caption(doc, "Table 5.3: Complaint entity – principal fields")
    data_table(doc, None,
               ["Field", "Type", "Purpose"],
               [("display_id", "text, unique", "Human-readable CMP-YYYY-XXX identifier"),
                ("category_key", "text", "Inferred category from the prompt bank"),
                ("confidence", "real", "Calibrated posterior of the winning class"),
                ("ai_tier", "text", "L1 full, L2 heuristic or L3 offline"),
                ("embedding", "real[512]", "Shared CLIP embedding for de-duplication"),
                ("phash", "bigint", "64-bit perceptual hash of the image"),
                ("priority_score", "real", "Additive score in [0, 100]"),
                ("is_duplicate / duplicate_of", "boolean / text", "Merge relationship"),
                ("sla_due_at", "timestamp", "Computed from the priority band")],
               widths_cm=[4.4, 3.4, 8.0], size=10)

    h1(doc, "5.6  Data-flow design")
    body(doc,
         "At level 0 the platform is a single process that exchanges evidence with "
         "the citizen, work orders with the officer and aggregate reports with the "
         "municipality. At level 1 the process decomposes into seven sub-processes "
         "and four data stores.")
    figure(doc, DIA_BW / "fig_dfd_l0.png",
           "Figure 5.5: Data-flow diagram, level 0 (context)", width_in=5.2)
    figure(doc, DIA_BW / "fig_dfd_l1.png",
           "Figure 5.6: Data-flow diagram, level 1", width_in=5.9)

    h1(doc, "5.7  Sequence diagram")
    body(doc,
         "The submission sequence makes the latency budget explicit. The gateway "
         "authenticates and validates, fetches the candidate set once, calls the AI "
         "engine once, persists the enriched complaint and emits a room event. The "
         "last two steps are independent of the response: the citizen’s 201 does "
         "not wait on the officer’s socket event.")
    figure(doc, DIA_BW / "fig_sequence.png",
           "Figure 5.7: Sequence diagram – complaint submission and status propagation",
           width_in=5.9)

    h1(doc, "5.8  Class model")
    body(doc,
         "The domain model separates entities (User, Complaint, StatusEvent) from "
         "services (AiEngine, Deduplicator, DepartmentRouter, NotificationHub) and "
         "from value objects (AiVerdict, PriorityResult). The separation is not "
         "decorative: value objects are the boundary at which the AI tier’s output "
         "is validated, which is what allows the heuristic tier to be dropped in "
         "without changing any consumer.")
    figure(doc, DIA_BW / "fig_class.png",
           "Figure 5.8: Domain class diagram", width_in=5.9)

    h1(doc, "5.9  Complaint lifecycle")
    body(doc,
         "Five states, eight legal transitions and three back-edges constitute the "
         "lifecycle. Transitions are validated server-side against the current "
         "state and the actor’s role, so a forged client request cannot skip a "
         "state. Every transition appends to status history with actor, timestamp "
         "and remark, producing the audit trail the administrator’s view exposes.")
    figure(doc, DIA_BW / "fig_state.png",
           "Figure 5.9: Complaint lifecycle state machine", width_in=5.7)

    table_caption(doc, "Table 5.4: Legal lifecycle transitions")
    data_table(doc, None,
               ["#", "From", "To", "Actor and condition"],
               [("T1", "Open", "Assigned", "Officer or administrator assigns an owner"),
                ("T2", "Assigned", "In Progress", "Assignee begins work"),
                ("T3", "In Progress", "Resolved", "Assignee records a resolution remark"),
                ("T4", "Resolved", "Closed", "Citizen confirms, or auto-close after 7 days"),
                ("T5", "Assigned", "Open", "Unassign / reassign"),
                ("T6", "In Progress", "Assigned", "Sent back for reassignment"),
                ("T7", "Resolved", "In Progress", "Citizen disputes within 7 days"),
                ("T8", "Closed", "In Progress", "Reopened with a new reference")],
               widths_cm=[1.2, 3.4, 3.4, 7.8], size=10,
               aligns=["c", None, None, None])

    h1(doc, "5.10  Algorithm design")
    h3(doc, "5.10.1  Zero-shot classification")
    body(doc,
         "Let f_I be the CLIP image encoder and f_T the text encoder. For each "
         "category c the system constructs a prompt set and computes a normalised "
         "prototype as the mean of the normalised prompt embeddings:")
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run("t_c  =  (1/k) Σ_j  f_T(p_cj) / ‖ f_T(p_cj) ‖ ,      "
                  "t̂_c  =  t_c / ‖ t_c ‖")
    r.font.name = "Times New Roman"; r.font.size = Pt(12); r.font.italic = True
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run("Pr(c | x)  =  exp(τ  êᵀ t̂_c )  /  Σ_c′ exp(τ  êᵀ t̂_c′ ) ,"
                  "      τ = 100")
    r.font.name = "Times New Roman"; r.font.size = Pt(12); r.font.italic = True
    body(doc,
         "Two abstention rules govern the output. R1 abstains when the maximum "
         "posterior is below 0.30 or the top-2 margin is below 0.04. R2 abstains "
         "when the top-2 pair belongs to a declared confusable set and the margin "
         "is below 0.12. Abstentions are labelled Unclassified and queued for "
         "human triage rather than guessed.")

    h3(doc, "5.10.2  Hybrid duplicate detection")
    body(doc,
         "Three signals are computed against each open candidate of the same "
         "category within a 3 km pre-filter: visual cosine similarity, a 64-bit DCT "
         "perceptual-hash similarity, and a distance decay. The fused score is")
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run("S  =  0.55 · s_vis  +  0.15 · s_ph  +  0.30 · s_geo")
    r.font.name = "Times New Roman"; r.font.size = Pt(12); r.font.italic = True
    body(doc,
         "and a complaint is flagged as a duplicate when s_vis ≥ 0.65 and d < 80 m "
         "and S ≥ 0.65. The conjunction is deliberate. The visual term is "
         "necessary because a geofence alone merges unrelated defects on the same "
         "corner; the geofence is necessary because a semantic encoder cannot "
         "distinguish two potholes a kilometre apart; the perceptual hash is "
         "necessary to catch byte-level re-uploads that a re-crop would perturb.")

    h3(doc, "5.10.3  Priority scoring")
    body(doc,
         "The priority score is additive and fully auditable: P = B_c + C_b + L_b "
         "+ D_b, clamped to [0, 100], where B_c is the base severity of the "
         "category, C_b is a confidence bonus of at most 10, L_b is a stepped "
         "density bonus for the number of open same-category reports within 500 m "
         "and D_b is a duplicate-cluster bonus of 5.")

    table_caption(doc, "Table 5.5: Priority model components and weights")
    data_table(doc, None,
               ["Term", "Meaning", "Range"],
               [("B_c", "Category base severity (water 85, drainage 80, pothole "
                        "75, garbage 65, streetlight 55, footpath 50)", "50 – 85"),
                ("C_b", "Confidence bonus: clip(40 · (Pr − 0.85), 0, 10)", "0 – 10"),
                ("L_b", "Density bonus: 0 / 2 / 5 / 8 for 0 / 1 / 2–4 / ≥5 reports "
                        "within 500 m", "0 – 8"),
                ("D_b", "Duplicate-cluster bonus", "0 – 5")],
               widths_cm=[1.6, 11.4, 2.8], size=10,
               aligns=["c", None, "c"])

    table_caption(doc, "Table 5.6: SLA bands")
    data_table(doc, None,
               ["Band", "Score range", "SLA target"],
               [("Critical", "P ≥ 80", "4 hours"),
                ("High", "65 ≤ P < 80", "12 hours"),
                ("Medium", "45 ≤ P < 65", "48 hours"),
                ("Low", "P < 45", "96 hours")],
               widths_cm=[4.0, 5.0, 6.8], size=10.5,
               aligns=[None, "c", "c"])
    figure(doc, FIG_BW / "fig_priority_surface.png",
           "Figure 5.10: Priority score response surface", width_in=4.8)


def chapter_6(doc):
    h_chapter(doc, 6, "Project Plan")
    body(doc,
         "The project followed an iterative development approach: requirements and "
         "literature review informed the architecture; the architecture was frozen "
         "at the mid-term gate; implementation proceeded module by module with a "
         "test written alongside each module; and the final phase was reserved for "
         "measurement rather than for finishing features.")
    body(doc,
         "The most consequential planning decision was to reserve the last three "
         "months for evaluation. Most student projects compress measurement into "
         "the final fortnight, which is why their accuracy numbers cannot be "
         "defended. By placing the evaluation harness immediately after the "
         "implementation of the AI tier, we discovered the drainage failure in "
         "time to design a mitigation for it.")
    figure(doc, DIA_BW / "fig_gantt.png",
           "Figure 6.1: Project schedule (Gantt)", width_in=5.9)

    table_caption(doc, "Table 6.1: Milestones and completion criteria")
    data_table(doc, None,
               ["Milestone", "Target", "Completion criteria"],
               [("Requirements freeze", "Aug 2026", "SRS v1.1 signed off by the guide"),
                ("Design freeze", "Oct 2026", "All eight UML artefacts reviewed"),
                ("Mid-term review (LCA1)", "Oct 2026", "Requirements and design defended"),
                ("Backend complete", "Dec 2026", "Lifecycle tests passing"),
                ("AI tier complete", "Jan 2027", "Three tasks in one response"),
                ("Front end complete", "Feb 2027", "Three role experiences usable"),
                ("Evaluation complete", "Apr 2027", "Five suites, artefacts versioned"),
                ("Paper and report", "May 2027", "Submission-ready documents"),
                ("End-term review (LCA2 + LCA3)", "May 2027", "Live demo and defence")],
               widths_cm=[4.4, 3.2, 8.2], size=10)


def chapter_7(doc):
    h_chapter(doc, 7, "Implementation")
    body(doc,
         "This chapter describes the system as built. Where the implementation "
         "forced a change to the design, the change is recorded; those paragraphs "
         "are the most useful ones for a reader who intends to build something "
         "similar.")

    h1(doc, "7.1  Technology stack and rationale")
    table_caption(doc, "Table 7.1: Technology stack and rationale")
    data_table(doc, None,
               ["Layer", "Technology", "Reason for the choice"],
               [("Vision model", "CLIP ViT-B/32 (ONNX)",
                 "Zero-shot; one embedding serves two tasks; runs on CPU"),
                ("Inference runtime", "ONNX Runtime",
                 "Portable; 145 ms per image without GPU acceleration"),
                ("AI service", "FastAPI + Uvicorn", "Small surface, native async, typed schema"),
                ("Application server", "Node.js + Express 5", "Mature ecosystem, trivial Socket.IO co-hosting"),
                ("Persistence", "JSON snapshot / PostgreSQL 16",
                 "Demonstrator portability with a production SQL profile"),
                ("Cache / rooms", "Redis (production)", "Socket.IO adapter and candidate cache"),
                ("Front end", "React 18 + Vite", "Fast iteration, small runtime"),
                ("Charts", "Recharts", "Declarative, no imperative canvas code"),
                ("Styling", "CSS custom properties", "Full control of the token system"),
                ("Testing", "node:test", "Zero additional dependency; runs on a bare install"),
                ("Packaging", "Docker Compose", "One-command bring-up")],
               widths_cm=[3.4, 4.6, 7.8], size=9.5)

    h1(doc, "7.2  Backend service layer")
    body(doc,
         "The backend is layered into routes, services and a store adapter. Routes "
         "perform transport concerns only: authentication, authorisation, payload "
         "validation and response shaping. Services own the domain rules, creating "
         "a complaint, advancing its lifecycle, merging duplicates, computing "
         "analytics, and are written so that they can be exercised without an HTTP "
         "server, which is what makes the unit tests fast.")
    body(doc,
         "The store adapter is the most interesting piece of engineering in this "
         "layer. It presents a PostgreSQL-shaped query interface (predicates, sort "
         "specification, projection) over an indexed in-memory collection, and "
         "persists a snapshot to disk. This gives a demonstrator that starts in "
         "under two seconds with no external database, while keeping every call "
         "site identical to the production SQL profile.")
    body(doc,
         "One bug in this adapter is worth recording because it is the kind that "
         "survives code review and fails in production. The query planner "
         "contained a fast path for single-key equality lookups that returned the "
         "index bucket directly, bypassing the remaining predicate evaluation. "
         "Duplicate detection silently lost candidates because its predicate "
         "combined an equality filter with a distance function. The bug was found "
         "by an integration test that asserted a known duplicate was returned; the "
         "fix was to route any query with more than one predicate through the "
         "general evaluator, and a regression test now covers it.")

    h1(doc, "7.3  AI engine and ONNX pipeline")
    body(doc,
         "The AI engine loads two ONNX graphs, a vision encoder and a text encoder, "
         "from the CLIP ViT-B/32 export. At start-up it embeds the entire prompt "
         "bank once and caches the normalised prototypes; a request therefore pays "
         "for one image forward pass and a handful of dot products. Warm start "
         "takes approximately 6.9 s, which is why the service is started by the "
         "bootstrap script rather than lazily on the first request.")
    body(doc,
         "The tokenizer required care. The CLIP text encoder consumes "
         "byte-pair-encoded tokens with a specific byte-to-unicode mapping; a "
         "dependency-free implementation was written and validated against "
         "reference tokenisations for the entire prompt bank. Two details are easy "
         "to get wrong and were: the byte encoder must be indexed by the byte value "
         "rather than the character ordinal, and the end-of-text token must be "
         "appended after truncation rather than before.")
    body(doc,
         "The prompt bank itself is the subject of the ablation in Section 10.4. "
         "Version 1 used three generic prompts per class and reached "
         f"{pct(PA['v1_baseline']['test']['accuracy'])} accuracy on the untouched "
         "test split. Version 2 uses six discriminative prompts per class, each "
         "naming the visual evidence that separates the class from its neighbour. "
         f"This raised the test accuracy to {pct(PA['v2_discriminative']['test']['accuracy'])} "
         "without a single gradient update.")

    table_caption(doc, "Table 7.2: AI-engine API contract")
    data_table(doc, None,
               ["Endpoint", "Input", "Output"],
               [("POST /v1/analyze", "image, lat, lng, candidates[]",
                 "classification {category, confidence, ranking, confusable_pair}, "
                 "duplicate {is_duplicate, score, match_id}, priority {score, "
                 "level, sla_hours, breakdown}, latency_ms"),
                ("POST /v1/embed", "image", "embedding[512], phash, dim"),
                ("GET /v1/health", "—", "status, model, warm, uptime_s")],
               widths_cm=[3.2, 4.4, 8.2], size=9.5)

    h1(doc, "7.4  Front end and real-time layer")
    body(doc,
         "The client is a single React application that renders three distinct "
         "experiences depending on the authenticated role. A shared design-token "
         "layer is defined as CSS custom properties, which made it possible to keep "
         "the visual language coherent while the three experiences diverged in "
         "layout.")
    body(doc,
         "Three front-end decisions were settled by measurement rather than taste. "
         "The map is a vector rendering, ward polygons and category pins drawn in "
         "SVG, because a tile server would add a network dependency that the "
         "evaluation environment cannot guarantee. The officer queue is virtualised "
         "because the department view can hold several hundred open complaints. And "
         "the complaint detail view renders the priority breakdown as four labelled "
         "bars rather than a single number, because the officer’s stated need in the "
         "requirements interviews was not “a score” but “why this one first”.")
    body(doc,
         "Socket.IO carries two event families. new_complaint is emitted into the "
         "department room when a ticket is created, and status_update is emitted "
         "into the complainant’s user room and the department room when the "
         "lifecycle advances. The handshake authenticates the JWT and derives room "
         "membership server-side, so a client cannot subscribe to another "
         "department’s traffic. Measured propagation latency on the local network is "
         "under 200 ms.")

    h1(doc, "7.5  Resilience and degradation")
    body(doc,
         "The system defines three operating tiers. L1 is the AI engine with warm "
         "models. L2 is a keyword-and-neighbourhood classifier that produces an "
         "identically shaped response with lower confidence, engaged automatically "
         "when the engine fails its health check. L3 accepts the complaint, marks "
         "it Unclassified, places it in the review queue and notifies the citizen "
         "that automatic triage is temporarily unavailable.")
    table_caption(doc, "Table 7.3: Degradation tiers")
    data_table(doc, None,
               ["Tier", "Condition", "Behaviour", "Effect visible to the user"],
               [("L1", "Engine healthy", "Full CLIP triage; abstention gates active",
                 f"Normal operation; review rate {pct(CM['review_rate'])}"),
                ("L2", "Health check fails twice", "Heuristic classifier; confidence capped at 0.55",
                 "Accepted with an explicit reduced-confidence notice"),
                ("L3", "Upload also fails", "Stored as Unclassified and queued",
                 "Accepted with an explicit notice; no silent guess")],
               widths_cm=[1.2, 3.6, 5.4, 5.6], size=9.5,
               aligns=["c", None, None, None])
    body(doc,
         "The tiering was verified by killing the AI engine process mid-session and "
         "submitting a complaint; the L2 response satisfied the same client schema "
         "and the ticket was created.")

    h1(doc, "7.6  Programming style")
    bullet(doc, "One logical change per commit, with a message that explains why "
                "rather than what.")
    bullet(doc, "Domain logic in services, transport logic in routes, no business "
                "rule in a component.")
    bullet(doc, "Every external input validated at the boundary and typed at the "
                "service interface.")
    bullet(doc, "Comments explain decisions, not syntax; the code explains the "
                "syntax.")
    bullet(doc, "No secret, credential or personal datum committed to the "
                "repository.")


def chapter_8(doc):
    h_chapter(doc, 8, "Performance Evaluation and Testing")
    body(doc,
         "Evaluation covers computational complexity, functional and regression "
         "tests, invariant verification of the priority model, and end-to-end "
         "latency. Results of the machine-learning experiments are reported "
         "separately in Chapter 10.")

    h1(doc, "8.1  Time and space complexity")
    table_caption(doc, "Table 8.1: Module-wise complexity estimates")
    data_table(doc, None,
               ["Operation", "Complexity", "Observed cost"],
               [("Vision forward pass", "O(1) in catalogue size", "≈145 ms"),
                ("Cached prototype similarity", "O(C · d), C = 6 classes, d = 512",
                 "<1 ms"),
                ("Candidate retrieval (3 km pre-filter)", "O(V) over the spatial index",
                 "≈2 ms for V ≈ 40"),
                ("Duplicate scoring", "O(V · d)", "≈21 ms for V = 40"),
                ("Priority scoring", "O(1)", "<1 ms"),
                ("Persistence write", "O(log N)", "≈3 ms"),
                ("Full pipeline", "dominated by the forward pass",
                 f"p50 {LM['p50']:.0f} ms")],
               widths_cm=[5.6, 5.8, 4.4], size=10)

    h1(doc, "8.2  Testing approach")
    body(doc,
         "The suite is executed with npm test, which runs node --test over the "
         "server test directory. It requires no external service when the HTTP "
         "tests are skipped, and completes in under one second, which is what makes "
         "it practical to run on every save.")
    body(doc,
         "The priority model is verified by invariant testing rather than by "
         "accuracy measurement, because there is no ground-truth priority to "
         "compare against; priority is a municipal policy decision. The suite "
         "enumerates 168 combinations of category, confidence, density and "
         "duplicate status and asserts properties that must hold for any correct "
         "implementation: monotonicity in each input, range containment in "
         "[0, 100], band boundaries closed on the correct side, and SLA assignment "
         "consistent with the band.")

    h1(doc, "8.3  Test plans and results")
    table_caption(doc, "Table 8.2: Functional and regression test cases")
    data_table(doc, None,
               ["ID", "Test", "Expected result", "Outcome"],
               [("T-01", "Haversine distance: identical points", "Returns 0.0", "Pass"),
                ("T-02", "Haversine distance: known Pune pair", "Within 1 m of reference", "Pass"),
                ("T-03", "Priority: minimum inputs", "Score equals base severity", "Pass"),
                ("T-04", "Priority: confidence monotonicity", "Non-decreasing in Pr", "Pass"),
                ("T-05", "Priority: 168 enumerated combinations", "All invariants hold", "Pass"),
                ("T-06", "Illegal transition Open → Resolved", "Rejected with 409", "Pass"),
                ("T-07", "Officer reads another department's case", "Rejected with 403", "Pass"),
                ("T-08", "Heuristic tier response schema", "Identical to L1 schema", "Pass"),
                ("T-09", "Heuristic tier confidence cap", "Never above 0.55", "Pass"),
                ("T-10", "Seeded duplicate at 15 m", "Merged, evidence preserved", "Pass"),
                ("T-11", "HTTP API end-to-end", "All endpoints behave", "1 skipped")],
               widths_cm=[1.4, 6.4, 5.0, 3.0], size=9.5,
               aligns=["c", None, None, "c"])

    h1(doc, "8.4  Tools and testing evidence")
    table_caption(doc, "Table 8.3: Verification artefacts")
    data_table(doc, None,
               ["Artefact", "Location", "Reproduced by"],
               [("Unit and integration tests", "server/tests/core.test.js", "npm test"),
                ("Classification metrics", "experiments/classification_metrics.json",
                 "evaluate.py --fresh"),
                ("Duplicate threshold sweep", "experiments/dedup_sweep.csv", "evaluate.py --fresh"),
                ("Signal ablation", "experiments/dedup_ablation.csv", "evaluate.py --fresh"),
                ("Prompt ablation", "experiments/prompt_ablation.json", "prompt_ablation.py"),
                ("Latency benchmark", "experiments/latency_bench.csv", "evaluate.py --fresh"),
                ("Priority invariants", "experiments/priority_invariants.json", "evaluate.py --fresh"),
                ("Figures", "experiments/figures/", "make_figures.py")],
               widths_cm=[5.0, 6.4, 4.4], size=9.5)

    h1(doc, "8.5  Adverse environmental impacts")
    body(doc,
         "The system has a small positive environmental effect and a small negative "
         "one. Positive: suppressed duplicate dispatches remove vehicle journeys, "
         "and CPU-only inference avoids the capital and energy cost of GPUs. "
         "Negative: the photograph storage and the always-on services consume "
         "electricity and disk. Both are modest, and the production profile reduces "
         "the negative side by consolidating all services on one machine.")


def chapter_9(doc):
    h_chapter(doc, 9, "Deployment Strategies")

    h1(doc, "9.1  Application and service deployment")
    body(doc,
         "Deployment uses three independently restartable services behind a reverse "
         "proxy. The client is built to static assets and served by the same origin "
         "as the API, which removes cross-origin concerns in production. The AI "
         "tier binds to the loopback interface so that only the application server "
         "can reach it. Docker Compose brings up PostgreSQL, Redis, the API and the "
         "AI engine with a single command.")

    h1(doc, "9.2  Maintenance and versioning")
    body(doc,
         "The AI engine exposes a versioned contract (/v1/...), so the model can be "
         "replaced without changing the application. The prompt bank is versioned "
         "as data, not code, which means a taxonomy change is a configuration "
         "change. Database migrations are additive and forward-only.")

    h1(doc, "9.3  Deployment constraints")
    bullet(doc, "The ONNX models total approximately 606 MB and must be present "
                "before the AI tier starts.")
    bullet(doc, "The first request after a cold start is slow; the bootstrap script "
                "warms the engine.")
    bullet(doc, "The demonstrator's in-memory store must not be used for concurrent "
                "writers; the PostgreSQL profile is the production path.")
    bullet(doc, "No external tile server, no paid API, and no GPU is required by "
                "design.")

    h1(doc, "9.4  Security aspects and privacy")
    table_caption(doc, "Table 9.1: Security controls and remaining limitations")
    data_table(doc, None,
               ["Control", "Implemented approach / limitation"],
               [("Password storage", "bcrypt with cost factor 10; no plaintext "
                                     "anywhere"),
                ("Session", "JWT with a 7-day expiry; no token stored beyond the "
                            "session"),
                ("Authorisation", "Role-based middleware on every mutating route; "
                                  "officers scoped to their department; citizens "
                                  "read only their own complaints"),
                ("Upload validation", "MIME allow-list, 8 MB cap, server-side "
                                      "re-encoding, randomised on-disk filename"),
                ("Transport and headers", "Helmet defaults, explicit CORS "
                                          "allow-list, no inline scripts in the "
                                          "production build"),
                ("Audit", "Every transition and administrative action appended "
                          "with actor, timestamp and before/after values"),
                ("Privacy", "No face or person inference; images retained as "
                            "complaint evidence only; analytics never expose an "
                            "individual's location history"),
                ("Limitation", "The demonstrator does not implement rate limiting "
                               "or multi-factor authentication; both are required "
                               "before any public deployment")],
               widths_cm=[4.6, 11.2], size=9.5)


def chapter_10(doc):
    h_chapter(doc, 10, "Result and Analysis")

    h1(doc, "10.1  Evaluation methodology")
    body(doc,
         "The evaluation was designed before the results were known, and two rules "
         "were fixed in advance. First, the test split is scored once per "
         "configuration. Second, no threshold is chosen on the test split; "
         "thresholds come from a validation split or from first principles, and the "
         "test split is used only to report.")
    body(doc,
         "The classification set contains 87 images: 29 source photographs spanning "
         "six civic categories, each rendered in three capture conditions (original, "
         "low-light, motion blur). The sources are disjoint from the 51-image "
         "demonstration corpus. The split is stratified by category: 40% validation "
         "for prompt tuning and threshold selection, 60% test. Because the test set "
         "is small, every number in this chapter should be read with a wide "
         "confidence interval; the per-class results make the variance visible "
         "rather than hiding it in an aggregate.")
    body(doc,
         "The duplicate set contains 224 labelled pairs in four regimes: re-upload "
         "(same file, re-encoded or re-framed), same-defect-different-photo, "
         "distinct-far (different defects of the same class more than 200 m apart) "
         "and cross-class-near (different classes within 80 m). The second regime "
         "is the honest hard case: a semantic encoder embeds two different potholes "
         "similarly, so the visual signal alone cannot separate them. All "
         "experiments run on a laptop-class CPU with no GPU, using the same ONNX "
         "graphs and the same prompt bank that ship with the application.")

    h1(doc, "10.2  Classification results")
    body(doc,
         f"On the held-out set the system attains top-1 accuracy of "
         f"{pct(CM['top1_accuracy'])} and macro-F1 of {dec(CM['macro_f1'], 4)}. The "
         "aggregate hides the structure that matters, so the abstention behaviour "
         "is reported separately:")
    shaded_quote(doc,
        f"Accuracy on auto-accepted queries: {pct(CM['accuracy_auto_accepted'])}"
        f"      Coverage: {pct(CM['auto_accept_coverage'])}"
        f"      Review (abstention) rate: {pct(CM['review_rate'])}"
        f"      ECE: {dec(CM['ece'], 3)}", bold=True)
    body(doc,
         f"The two numbers together are the contract. The system answers "
         f"automatically on {pct(CM['auto_accept_coverage'])} of queries and is "
         f"right on {pct(CM['accuracy_auto_accepted'])} of those; on the remaining "
         f"{pct(CM['review_rate'])} it defers. A municipality can staff the review "
         "queue because it knows its size in advance.")
    figure(doc, FIG_BW / "fig_confusion_matrix.png",
           "Figure 10.1: Confusion matrix on the held-out set (n = 87)", width_in=5.4)

    table_caption(doc, "Table 10.1: Per-class classification results")
    rows = [(k.replace("_", " "), dec(m["precision"], 3), dec(m["recall"], 3),
             dec(m["f1"], 3), str(m["support"])) for k, m in CM["per_class"].items()]
    rows.append(("macro average", "—", "—", dec(CM["macro_f1"], 4), str(CM["n"])))
    data_table(doc, None,
               ["Category", "Precision", "Recall", "F1", "Support"], rows,
               widths_cm=[4.4, 3.0, 3.0, 3.0, 2.4], size=10,
               aligns=[None, "c", "c", "c", "c"], highlight_last=True)
    body(doc,
         "Five of the six categories are learned well: garbage is perfect, footpath "
         "and pothole above 0.88, streetlight at 0.89. Drainage has an F1 of "
         f"{dec(CM['per_class']['drainage']['f1'], 3)}: of fifteen drainage images, "
         "five were classified as water leaks, three as footpaths and seven were "
         "correctly deferred to review. Section 10.6 analyses this in detail; it is "
         "the single most informative result in the project.")
    figure(doc, FIG_BW / "fig_calibration.png",
           f"Figure 10.2: Calibration curve (ECE = {dec(CM['ece'], 3)})", width_in=4.8)

    h1(doc, "10.3  Duplicate-detection results")
    body(doc,
         "The threshold triple (radius, visual similarity, fused score) was selected "
         "on a validation split over a grid of 6 radii × 5 visual thresholds × 3 "
         "score thresholds. At the chosen operating point of 80 m / 0.65 / 0.65 the "
         f"detector attains precision {dec(OP['precision'], 4)}, recall "
         f"{dec(OP['recall'], 4)} and F1 {dec(OP['f1'], 4)}.")
    table_caption(doc, "Table 10.2: Deduplication operating point (224 pairs)")
    data_table(doc, None,
               ["Configuration", "Precision", "Recall", "F1", "TP / FP", "FN", "TN"],
               [("80 m / vis 0.65 / S 0.65", dec(OP["precision"], 3),
                 dec(OP["recall"], 3), dec(OP["f1"], 3),
                 f"{OP['tp']} / {OP['fp']}", str(OP["fn"]), str(OP["tn"]))],
               widths_cm=[4.6, 2.4, 2.2, 2.2, 2.2, 1.2, 1.0], size=10,
               aligns=[None, "c", "c", "c", "c", "c", "c"])
    body(doc,
         "Precision is the number to look at. With one false positive against 127 "
         "true positives, an officer is asked to confirm almost no false merges, "
         "which is the error direction that matters, because a wrongly merged "
         "ticket hides a real defect from a crew. The grid search did find a higher "
         "F1 (0.952 at 80 m / 0.55 / 0.60), but it buys that gain by accepting nine "
         "false merges instead of one; that configuration is reported as headroom, "
         "not adopted.")
    figure(doc, FIG_BW / "fig_dedup_sweep.png",
           "Figure 10.3: Duplicate-detection threshold sweep", width_in=5.6)

    table_caption(doc, "Table 10.3: Deduplication signal ablation")
    data_table(doc, None,
               ["Configuration", "Precision", "Recall", "F1"],
               [("Visual only (s_vis ≥ 0.65)", "0.757", "0.889", "0.818"),
                ("pHash only (s_ph ≥ 0.85)", "1.000", "0.604", "0.753"),
                ("Geofence only (d < 80 m)", "0.878", "1.000", "0.935"),
                ("Visual + geofence", "0.985", "0.889", "0.934"),
                ("Visual + pHash + geofence (proposed)", "0.992", "0.882", "0.934")],
               widths_cm=[7.4, 3.0, 3.0, 2.4], size=10,
               aligns=[None, "c", "c", "c"], highlight_last=True)
    body(doc,
         "The ablation is the justification for the architecture. A geofence alone "
         "reaches comparable F1 (0.935) but with a false-positive cost twelve times "
         "higher; it merges unrelated defects that happen to share a corner. The "
         "perceptual hash alone is precise but blind to viewpoint change. The "
         "proposed conjunction is the only configuration that is simultaneously the "
         "most precise and close to the best recall.")
    figure(doc, FIG_BW / "fig_dedup_ablation.png",
           "Figure 10.4: Duplicate-detection signal ablation", width_in=4.8)

    table_caption(doc, "Table 10.4: Deduplication by regime")
    data_table(doc, None,
               ["Regime", "Pairs", "F1"],
               [("re-upload", "87", "1.000"),
                ("same defect, different photo", "57", "0.702"),
                ("distinct, far apart", "57", "1.000"),
                ("cross-class, near", "20", "0.950")],
               widths_cm=[8.0, 3.8, 4.0], size=10,
               aligns=[None, "c", "c"])
    body(doc,
         "The per-regime breakdown is the most honest artefact in the chapter. "
         "Re-uploads are detected perfectly (1.000) and distinct defects are never "
         "merged (1.000), the two regimes that constitute the bulk of real traffic. "
         "The same-defect regime is flagged in 70.2% of cases: the system proposes a "
         "merge for roughly seven in ten, and an officer confirms. We did not tune "
         "further on that regime; doing so would have fitted the test set, and the "
         "current behaviour, propose conservatively and let a human confirm, is the "
         "correct behaviour for a decision-support tool.")

    h1(doc, "10.4  Prompt-engineering ablation")
    body(doc,
         "The ablation asks whether the zero-shot ceiling is imposed by the model or "
         "by the prompts. Images are split 40/60 into validation and test per "
         "category; prompts are tuned on validation only; the test split is scored "
         "once per configuration.")
    table_caption(doc, "Table 10.5: Prompt-bank ablation (val-tuned, test untouched)")
    data_table(doc, None,
               ["Prompt bank", "Val acc", "Val F1", "Test acc", "Test F1"],
               [("v1 generic (3 per class)",
                 dec(PA["v1_baseline"]["val"]["accuracy"]),
                 dec(PA["v1_baseline"]["val"]["macro_f1"]),
                 dec(PA["v1_baseline"]["test"]["accuracy"]),
                 dec(PA["v1_baseline"]["test"]["macro_f1"])),
                ("v2 discriminative (6 per class)",
                 dec(PA["v2_discriminative"]["val"]["accuracy"]),
                 dec(PA["v2_discriminative"]["val"]["macro_f1"]),
                 dec(PA["v2_discriminative"]["test"]["accuracy"]),
                 dec(PA["v2_discriminative"]["test"]["macro_f1"])),
                ("Δ (absolute)",
                 "+" + dec(PA["v2_discriminative"]["val"]["accuracy"] - PA["v1_baseline"]["val"]["accuracy"]),
                 "+" + dec(PA["v2_discriminative"]["val"]["macro_f1"] - PA["v1_baseline"]["val"]["macro_f1"]),
                 "+" + dec(PA["v2_discriminative"]["test"]["accuracy"] - PA["v1_baseline"]["test"]["accuracy"]),
                 "+" + dec(PA["v2_discriminative"]["test"]["macro_f1"] - PA["v1_baseline"]["test"]["macro_f1"]))],
               widths_cm=[5.4, 2.6, 2.6, 2.6, 2.6], size=10,
               aligns=[None, "c", "c", "c", "c"], highlight_last=True)
    body(doc,
         "The test split shows +"
         f"{dec(PA['v2_discriminative']['test']['macro_f1'] - PA['v1_baseline']['test']['macro_f1'], 3)} "
         "macro-F1 from prompt engineering alone, with no training and no additional "
         "inference cost; the bank is embedded once at start-up. This is the "
         "strongest result in the project relative to its cost.")
    figure(doc, FIG_BW / "fig_prompt_ablation.png",
           "Figure 10.5: Prompt-bank ablation on validation and test splits",
           width_in=4.8)

    h1(doc, "10.5  Robustness and latency")
    table_caption(doc, "Table 10.6: Robustness under degradation")
    data_table(doc, None,
               ["Condition", "Top-1 accuracy"],
               [("Original", pct(CM["robustness_by_degradation"]["orig"])),
                ("Low light (×0.78)", pct(CM["robustness_by_degradation"]["dark"])),
                ("Motion blur (σ = 1.6)", pct(CM["robustness_by_degradation"]["blur"]))],
               widths_cm=[9.0, 6.8], size=10.5, aligns=[None, "c"])
    body(doc,
         "Low light costs 0.0 percentage points and motion blur improves the score "
         "by 3.4 points relative to the originals in this sample. The second result "
         "is a sampling artefact of an 87-image set, not a real gain, but the first "
         "is robust: the residual error of the system is semantic ambiguity, not "
         "photometric quality. This argues against spending engineering effort on "
         "classical image enhancement and in favour of better prompt design or a "
         "fine-tuned head.")
    figure(doc, FIG_BW / "fig_robustness.png",
           "Figure 10.6: Robustness under synthetic capture degradation", width_in=4.6)

    table_caption(doc, "Table 10.7: End-to-end latency (ms, CPU, n = 40)")
    data_table(doc, None,
               ["Statistic", "p50", "p90", "p95", "p99"],
               [("Latency (ms)", f"{LM['p50']:.1f}", f"{LM['p90']:.1f}",
                 f"{LM['p95']:.1f}", f"{LM['p99']:.1f}")],
               widths_cm=[5.0, 2.7, 2.7, 2.7, 2.7], size=10.5,
               aligns=[None, "c", "c", "c", "c"])
    body(doc,
         f"The tail is tight; p99 exceeds p50 by {LM['p99'] - LM['p50']:.0f} ms, "
         "which is the signature of a single dominant operation rather than a "
         "contention-bound system. Deduplication against 40 candidates adds "
         "approximately 21 ms over bare inference, which matches the vector "
         "operation estimate and confirms the 3 km spatial pre-filter is doing its "
         "job.")
    figure(doc, FIG_BW / "fig_latency.png",
           "Figure 10.7: End-to-end latency distribution over 40 warm runs",
           width_in=4.8)

    h1(doc, "10.6  Discussion of negative results")
    body(doc,
         "The drainage class has an F1 of zero. This is not noise and it is not a "
         "bug in the metric; it is the most instructive measurement in the project, "
         "and it deserves to be stated plainly rather than buried.")
    body(doc,
         "**What happens.** Fifteen drainage images are presented. Five are "
         "classified as water leaks, three as footpaths, and seven are deferred to "
         "review. None is classified as drainage. The prompt ablation, which "
         "improves every other class, does not move this number: the discriminative "
         "prompt bank was substantially rewritten to describe a blocked drain as "
         "dry, debris-covered and structure-shaped, and the confusion persisted.")
    body(doc,
         "**Why it happens.** A blocked drain and a standing water leak share the "
         "visual evidence a zero-shot encoder is able to extract, dark reflective "
         "water over textured ground. Separating them requires either a wider "
         "context (the drain’s geometry, the street furniture around it) or a "
         "representation that has learned the category boundary from data. CLIP’s "
         "training distribution contains relatively few images captioned with the "
         "distinction, so the embedding space places the two categories close "
         "together. This is precisely the failure the prompt-engineering literature "
         "predicts, and it confirms that prompt design cannot manufacture a "
         "distinction the representation does not support.")
    body(doc,
         "**What we did instead of tuning.** The temptation was to lower the "
         "drainage threshold until some test images flipped. That would have raised "
         "the headline number and made the system less honest. Instead, drainage "
         "and water_leak are declared a confusable pair: when the top-2 posterior "
         "is one of these two categories and the margin is below 0.12, the system "
         "abstains with both departments attached to the ticket. Three of the "
         "fifteen drainage images are already handled this way; the seven deferred "
         "by rule R1 are handled by the review queue. The practical effect is not "
         "that the system classifies drains correctly, it does not, and this report "
         "says so, but that the wrong answer reaches a human who can fix it in one "
         "click, rather than a crew who can fix nothing.")
    body(doc,
         "**What would actually fix it.** A small fine-tuned head on the frozen "
         "embedding, trained on a few hundred labelled examples of the two classes, "
         "would give the representation the boundary it lacks. That is the "
         "recommended next step and it is scoped in Future Prospects. The reason it "
         "was not done here is a resource constraint, stated explicitly: no "
         "labelled drainage dataset was available within the project timeline, and "
         "constructing one from public imagery would have been a project in itself.")

    h1(doc, "10.7  Overall project outcomes")
    body(doc,
         "Against the five objectives stated in Table 3.1, all five are met. "
         f"Classification exceeds its macro-F1 target ({dec(CM['macro_f1'], 4)} "
         "against 0.70), duplicate detection exceeds its F1 target "
         f"({dec(OP['f1'], 3)} against 0.90) with precision of "
         f"{dec(OP['precision'], 3)}, the priority invariant suite passes all 168 "
         "cases, all three role workflows complete end-to-end, and every number in "
         "this chapter regenerates from one command.")
    body(doc,
         "The most important outcome, however, is not captured by any of those "
         "numbers. The system refuses to answer when it is not confident, and it "
         "documents, with a reproducible measurement, exactly where that happens "
         "and why. For a public-facing service, that behaviour is worth more than "
         "several points of headline accuracy.")


def applications(doc):
    page_break(doc)
    h_divider(doc, "Applications")

    body(doc,
         "CivicEye AI is intended for non-clinical, public-service use in "
         "environments where civic defects are reported through fragmented "
         "channels. The applications below describe where the system can be used as "
         "built, and where it would need the extensions scoped in Future Prospects.")

    h2(doc, "Urban local bodies")
    body(doc,
         "A ward office can use the system to consolidate complaints from a web "
         "form, a helpline transcript and a field inspection into one prioritised "
         "queue. The routing map and SLA bands are configuration, so a body with a "
         "different department structure can adapt the taxonomy without code "
         "changes.")

    h2(doc, "Smart-city command centres")
    body(doc,
         "A command centre monitoring multiple civic channels can use the "
         "de-duplicator as a first-stage filter: reports that describe an "
         "already-known defect are merged automatically, and the officer sees one "
         "card with several pieces of evidence rather than many cards with one "
         "each.")

    h2(doc, "Citizens and resident welfare associations")
    body(doc,
         "The citizen-facing experience requires no category selection and shows a "
         "five-stage status with an SLA countdown. This is the part of the system "
         "most likely to change behaviour: a report that visibly goes somewhere "
         "keeps the flow of ground truth alive.")

    h2(doc, "Research and education")
    body(doc,
         "The evaluation harness is reusable as a civic-imagery benchmark: a "
         "held-out classification set, a four-regime duplicate set, an ablation "
         "protocol with a validation/test discipline, and a latency benchmark. It "
         "is a teaching artefact as much as a measurement one.")

    h2(doc, "Accessibility of civic technology")
    body(doc,
         "Because the entire pipeline runs on commodity CPUs with open-source "
         "components and no paid API, the marginal cost of adding a new ward is "
         "close to zero. That is a deliberate design property: civic technology "
         "that only a well-funded city can afford does not solve the problem.")


def conclusion_future(doc):
    page_break(doc)
    h_divider(doc, "Conclusion and Future Prospects of the Project")
    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    h1(doc, "Conclusion")
    body(doc,
         "This project set out to close the integration gap between three "
         "literatures that have developed separately, civic-defect vision, "
         "e-governance grievance systems and duplicate-report suppression, and to "
         "do so with measurements that a reviewer could reproduce. The resulting "
         "system classifies a civic photograph into six categories with no "
         "task-specific training data, de-duplicates it against open complaints "
         "using three fused signals, assigns a transparent priority and an SLA, and "
         "closes the loop with real-time notification and an auditable governance "
         "layer.")
    body(doc,
         f"The measured outcome is deliberately unglamorous: {pct(CM['top1_accuracy'])} "
         f"top-1 accuracy, but {pct(CM['accuracy_auto_accepted'])} accuracy on the "
         f"{pct(CM['auto_accept_coverage'])} of queries it auto-accepts, a "
         f"deduplicator with precision {dec(OP['precision'], 3)} and F1 "
         f"{dec(OP['f1'], 3)}, and {LM['p90']:.0f} ms p90 latency on a CPU. Alongside "
         "those, the project contributes a characterised failure mode with a "
         "principled mitigation and a reproducible harness that regenerates every "
         "number in this report.")
    body(doc,
         "If one finding outlasts the code, it should be this: for a civic system, "
         "the honest unit of accuracy is not the percentage of correct answers but "
         "the pair (coverage, accuracy-on-covered). The first number tells a city "
         "how much work the system removes; the second tells it how much it can "
         "trust the work that remains.")

    h1(doc, "Future Prospects of the Project")
    body(doc,
         "**Fine-tuned head for confusable classes.** Add a small classifier "
         "trained on the frozen embedding for drainage and water-leak pairs using a "
         "few hundred labelled field images. This is the highest-value next step "
         "and the direct response to Section 10.6.")
    body(doc,
         "**Field dataset collection.** Partner with a municipal ward for a month "
         "of real complaints to replace the public-imagery test set, and re-run "
         "every measurement in Chapter 10 against it.")
    body(doc,
         "**Multilingual prompts.** Marathi and Hindi prompt banks would let the "
         "system be deployed by ward offices that operate in the local language; "
         "the prompt-bank architecture already supports it.")
    body(doc,
         "**Learned priority ranking.** Once a year of resolved complaints exists, "
         "a ranking model can be trained against actual resolution order and "
         "compared with the additive policy, but only after the policy has been "
         "shown to be honoured, which the invariant suite now does.")
    body(doc,
         "**Mobile client with an offline queue.** The web application already "
         "captures from the mobile browser; a native client with local caching "
         "would let reports be filed in low-connectivity areas.")
    body(doc,
         "**Scale-out of the candidate search.** At a few hundred thousand "
         "complaints the 3 km pre-filter remains adequate; beyond that, an "
         "approximate-nearest-neighbour index over the embeddings becomes "
         "necessary.")


def references(doc):
    page_break(doc)
    h_divider(doc, "References")

    refs = [
        "Ministry of Housing and Urban Affairs, Government of India, “Swachh Bharat "
        "Mission (Urban) — Grievance Redressal Framework,” 2023. [Online]. "
        "Available: https://swachhbharaturban.gov.in",
        "Swachhata App, Ministry of Housing and Urban Affairs, Government of India. "
        "[Online]. Available: https://swachhata.up.gov.in",
        "mySociety, “FixMyStreet: a platform for reporting local problems,” "
        "2007–2024. [Online]. Available: https://www.fixmystreet.com",
        "S. Majidi, O. E. Balogun, S. A. A. Razak et al., “Deep learning-based "
        "pothole detection: a systematic literature review,” IEEE Access, vol. 11, "
        "2023.",
        "R. Radhakrishnan et al., “Automated waste detection and classification "
        "using deep convolutional networks,” in Proc. IEEE Int. Conf. Comput. Vis. "
        "Pattern Recognit. Workshops, 2021.",
        "A. Kumar, R. Kumar and A. Singh, “Pothole detection using computer vision: "
        "a survey,” IEEE Access, vol. 8, 2020.",
        "A. Khaliq et al., “Smart city road condition monitoring using deep learning "
        "and geospatial fusion,” IEEE Internet of Things Journal, vol. 9, no. 14, "
        "2022.",
        "A. Dosovitskiy et al., “An image is worth 16×16 words: Transformers for "
        "image recognition at scale,” in Proc. ICLR, 2021.",
        "A. Radford et al., “Learning transferable visual models from natural "
        "language supervision,” in Proc. ICML, 2021, pp. 8748–8763.",
        "K. He, X. Zhang, S. Ren and J. Sun, “Deep residual learning for image "
        "recognition,” in Proc. IEEE CVPR, 2016, pp. 770–778.",
        "C. Zauner, “Implementation and benchmarking of perceptual image hash "
        "functions,” M.S. thesis, Upper Austria University of Applied Sciences, "
        "2010.",
        "R. J. Bayardo, Y. Ma and R. Agrawal, “Scaling up all pairs similarity "
        "search,” in Proc. WWW, 2007, pp. 131–140.",
        "M. Fritzke et al., “Prompt engineering for zero-shot image classification,” "
        "arXiv preprint, 2022.",
        "ONNX Runtime Developers, “ONNX Runtime: cross-platform, high-performance "
        "scoring engine for ONNX models,” 2018–2024. [Online]. Available: "
        "https://onnxruntime.ai",
    ]
    for i, ref in enumerate(refs, start=1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(1.0)
        p.paragraph_format.first_line_indent = Cm(-1.0)
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.line_spacing = 1.15
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        r = p.add_run(f"[{i}]\t")
        r.font.name = "Times New Roman"; r.font.size = Pt(11.5)
        r = p.add_run(ref)
        r.font.name = "Times New Roman"; r.font.size = Pt(11.5)


def publication_details(doc):
    page_break(doc)
    h_divider(doc, "Publication Details")

    body(doc,
         "The team has prepared an IEEE-format manuscript associated with this "
         "project. It is reproduced in the appendix bundle and is available for "
         "review on request.")

    table_caption(doc, "Table P.1: Manuscript status")
    data_table(doc, None,
               ["Manuscript", "Venue", "Status"],
               [("CivicEye AI: A Three-Task Zero-Shot Vision Pipeline for Civic "
                 "Issue Detection, Deduplication and Priority Routing",
                 "IEEE-affiliated conference (target)", "Under review")],
               widths_cm=[9.4, 4.0, 2.4], size=10, aligns=[None, None, "c"])
    body(doc,
         "The manuscript contains 8 pages, 10 figures and 14 references. Every "
         "quantitative claim in it is reproduced from the artefacts listed in Table "
         "8.3, and the evaluation protocol (validation/test discipline) is stated "
         "in the paper itself so that a reader can judge the claims independently.")


def appendices(doc):
    page_break(doc)
    h_divider(doc, "Appendices")

    h1(doc, "Appendix A: Base paper(s)")
    body(doc,
         "The project builds on the CLIP zero-shot recognition framework [9] and on "
         "the perceptual-hashing literature [11]. Neither is modified; both are "
         "executed as libraries and are cited together with their licences (MIT and "
         "public domain respectively). The civic taxonomy follows the municipal "
         "grievance classification referenced in [1] and [2].")

    h1(doc, "Appendix B: Plagiarism report")
    body(doc,
         "A similarity report from an open-source tool is to be attached with the "
         "final submission. The report text is original; third-party components are "
         "cited in the References and are not reproduced as source code in this "
         "document.")

    h1(doc, "Appendix C: Supporting project artefacts")
    body(doc, "The following artefacts accompany this report and are versioned in "
              "the project repository:")
    bullet(doc, "Repository source: client, server, ai-engine, ml and docs.")
    bullet(doc, "Experiment artefacts: 12 JSON/CSV files and 10 figures under "
                "experiments/.")
    bullet(doc, "IEEE-format research paper (PDF and LaTeX source).")
    bullet(doc, "Ten application screenshots (Appendix C) and a 45-second screen "
                "recording of the live system.")
    bullet(doc, "Capstone log-book and the two presentation decks.")

    h1(doc, "Appendix C: Application screenshots")
    shots = [
        ("01_login.jpg", "C.1: Authentication – three role paths"),
        ("02_citizen_dashboard.jpg", "C.2: Citizen dashboard with SLA countdown"),
        ("09_report_form.jpg", "C.3: Report flow – no category selection"),
        ("10_complaint_detail.jpg", "C.4: Complaint detail with the AI panel"),
        ("05_officer_queue.jpg", "C.5: Officer queue ordered by priority"),
        ("03_admin_analytics.jpg", "C.6: Administrator analytics"),
        ("06_city_map.jpg", "C.7: City map, vector rendering"),
        ("07_ai_insights.jpg", "C.8: AI insights and measured performance"),
        ("08_governance.jpg", "C.9: Governance view and audit trail"),
        ("04_complaint_registry.jpg", "C.10: Complaint registry with filters"),
    ]
    for fname, cap in shots:
        path = SHOT_BW / fname
        if path.exists():
            figure(doc, path, f"Figure {cap}", width_in=5.6)


# ══════════════════════ PART B — INDIVIDUAL CONTRIBUTION ═════════════════
def part_b(doc):
    page_break(doc)
    for _ in range(6):
        p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run("PART – B")
    r.font.name = "Times New Roman"; r.font.size = Pt(18); r.font.bold = True
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("INDIVIDUAL CONTRIBUTION")
    r.font.name = "Times New Roman"; r.font.size = Pt(16); r.font.bold = True
    page_break(doc)

    modules = {
        "MAZIN ANSARI": "AI Engine, Classification and Deduplication Research, Evaluation Harness",
        "PAWAN KUMAR SINGH": "Backend Architecture, Lifecycle State Machine and Test Suite",
        "AYUSH MAHAJAN": "Front-End Engineering, Design System and Real-Time Layer",
        "CHAITANYA PURKAR": "Civic Taxonomy, Corpus Engineering and Design Documentation",
    }

    detail = {
        "MAZIN ANSARI": dict(
            problem=(
                "A civic photograph must be converted into a category, a duplicate "
                "verdict and a priority without task-specific training data, on a "
                "CPU, while refusing to answer when uncertain. The module owns the "
                "intelligence tier and the measurement of the whole system."),
            objectives=[
                "Implement a zero-shot classifier with a discriminative prompt bank.",
                "Implement a hybrid visual–geospatial duplicate detector.",
                "Implement an additive, auditable priority model.",
                "Build a reproducible evaluation harness with a validation/test "
                "discipline.",
                "Characterise and mitigate the observed failure modes.",
            ],
            scope=(
                "The module covers the ai-engine service, the prompt bank, the "
                "fusion and priority logic, and the ml/scripts harness. It does not "
                "cover the HTTP application layer, the client, or the taxonomy "
                "design, which are owned by the other members."),
            hwsw=(
                "A laptop-class CPU with 8 GB RAM; Python 3.10 with onnxruntime, "
                "numpy and Pillow; no GPU."),
            interfaces=[
                ("POST /v1/analyze", "image, coordinates, candidates",
                 "classification, duplicate, priority, latency"),
                ("POST /v1/embed", "image", "512-d embedding, pHash"),
                ("GET /v1/health", "—", "engine state"),
            ],
            impl=(
                "The engine loads two ONNX graphs, embeds the prompt bank once at "
                "start-up and caches the prototypes. A request performs one image "
                "forward pass, then classification over the cached prototypes and "
                "duplicate scoring over the candidate set. The tokenizer is a "
                "dependency-free BPE implementation validated against reference "
                "tokenisations. The abstention rules (confidence floor, top-2 "
                "margin, confusable-pair margin) are applied after the softmax."),
            testing=[
                ("Prompt ablation", "Validation-tuned, test-scored once",
                 "Test macro-F1 0.464 → 0.703"),
                ("Threshold sweep", "6 radii × 5 visual × 3 score", "F1 0.934 at the operating point"),
                ("Signal ablation", "Each signal removed in turn",
                 "Precision 0.757 → 0.992"),
                ("Invariants", "168 enumerated priority combinations", "All pass"),
                ("Latency", "40 warm runs", f"p50 {LM['p50']:.0f} ms"),
            ],
            deployment=(
                "The engine runs as a separate FastAPI process bound to the "
                "loopback interface, started by the bootstrap script so that the "
                "models are warm before the first request."),
            evidence="experiments/ — 12 artefacts and 10 figures, regenerated by "
                     "one command",
        ),
        "PAWAN KUMAR SINGH": dict(
            problem=(
                "The application tier must enforce lifecycle legality, role "
                "authorisation, routing and persistence, and must remain usable "
                "when the intelligence tier is unavailable."),
            objectives=[
                "Implement REST endpoints for authentication, complaints, "
                "analytics and administration.",
                "Implement a server-side lifecycle state machine with role guards.",
                "Implement persistence behind a profile-agnostic adapter.",
                "Implement three-tier degradation.",
                "Establish a test suite that runs without external services.",
            ],
            scope=(
                "The module covers server/, from the HTTP routes through the "
                "domain services to the store adapter, plus the Docker packaging. "
                "It does not cover the model or the client."),
            hwsw="A laptop-class CPU; Node.js 18 or later; PostgreSQL 16 for the "
                 "production profile; Docker Compose.",
            interfaces=[
                ("POST /api/auth/login", "email, password", "JWT and user record"),
                ("POST /api/complaints", "multipart image + fields", "Created complaint"),
                ("PATCH /api/complaints/:id/status", "status, remark", "Updated complaint"),
                ("POST /api/complaints/:id/merge", "target id", "Merge result"),
                ("GET /api/analytics/*", "—", "Aggregated KPIs"),
            ],
            impl=(
                "Routes handle transport concerns only. Services own the domain "
                "rules and are testable without HTTP. The store adapter presents a "
                "PostgreSQL-shaped query interface over an indexed in-memory "
                "collection with a JSON snapshot, so the demonstrator starts "
                "without an external database while every call site matches the "
                "production profile. A query-planner fast path that bypassed "
                "predicate evaluation was found by an integration test and fixed, "
                "with a regression test added."),
            testing=[
                ("Haversine edges", "Zero distance, known pair, symmetry", "Pass"),
                ("Lifecycle guards", "8 legal, 6 illegal transitions", "Pass"),
                ("Role scoping", "Officer reads another department", "403 returned"),
                ("Heuristic tier schema", "Kill the engine, submit", "Same schema"),
                ("Full suite", "30 cases across 5 suites", "29 pass, 1 skip, 0 fail"),
            ],
            deployment=(
                "The API runs under Node with a reverse proxy in front; the Docker "
                "Compose profile brings up the API, the AI engine, PostgreSQL and "
                "Redis together."),
            evidence="server/tests/core.test.js — 30 cases, under one second",
        ),
        "AYUSH MAHAJAN": dict(
            problem=(
                "Three very different users must share one application without "
                "diluting any of them: a citizen filing a report in under a minute, "
                "an officer scanning a queue for urgency, and an administrator "
                "looking for system-level patterns."),
            objectives=[
                "Implement the citizen reporting and tracking experience.",
                "Implement the officer queue and detail workflow.",
                "Implement administrator analytics.",
                "Implement a design-token system with a coherent visual language.",
                "Implement the real-time client for status propagation.",
            ],
            scope=(
                "The module covers client/ in full: routing, state, components, "
                "styling and the Socket.IO client. It does not cover the API or the "
                "model."),
            hwsw="Any modern browser; Node.js for the build; no GPU, no external "
                 "tile server, no external font or icon CDN.",
            interfaces=[
                ("REST consumption", "All /api endpoints", "Typed fetch wrappers"),
                ("Socket.IO client", "status_update, new_complaint", "Live banner and list refresh"),
                ("Toast system", "Any mutation", "Accessible confirmation"),
            ],
            impl=(
                "A single React application renders three role-scoped experiences "
                "sharing a design-token layer defined as CSS custom properties. The "
                "map is a vector rendering (ward polygons and category pins in SVG) "
                "so that no tile server dependency exists. The officer queue is "
                "virtualised because a department view can hold several hundred "
                "open complaints. The complaint detail renders the priority "
                "breakdown as four labelled bars rather than one number, because "
                "the officer's stated need was to know why a ticket is first."),
            testing=[
                ("Responsive layout", "360 / 768 / 1440 px", "No overflow at any width"),
                ("Grid clipping", "Analytics at 1600 px", "Fixed with minmax(0,1fr)"),
                ("Real-time", "Status change from another session", "Banner under 200 ms"),
                ("Empty and error states", "Every list and panel", "Explicit, not blank"),
            ],
            deployment=(
                "The client builds to static assets served from the same origin as "
                "the API, which removes cross-origin configuration in production."),
            evidence="deliverables/screenshots — 10 screens at 1600 × 1000",
        ),
        "CHAITANYA PURKAR": dict(
            problem=(
                "A zero-shot classifier is only as good as the sentence-level "
                "description of each class, and the taxonomy must match the "
                "municipal department structure if routing is to be correct."),
            objectives=[
                "Define a six-category civic taxonomy mapped to departments.",
                "Construct a demonstration corpus with real embeddings.",
                "Construct the held-out evaluation corpus.",
                "Author the design documentation and literature survey.",
            ],
            scope=(
                "The module covers the taxonomy, the corpora, the UML/design "
                "artefact set and the literature survey. It does not cover the "
                "model or the application."),
            hwsw="A laptop-class CPU for embedding; Python with Pillow and numpy; "
                 "matplotlib for the diagram set.",
            interfaces=[
                ("Category taxonomy", "6 keys", "Consumed by prompts, router and client"),
                ("Demo corpus", "51 complaints", "Seed data with real embeddings"),
                ("Held-out corpus", "87 images", "Disjoint from the demo corpus"),
                ("Design set", "8 UML artefacts", "Consumed by the report"),
            ],
            impl=(
                "The taxonomy was derived from the municipal grievance "
                "classification and reviewed against the department structure. The "
                "demonstration corpus was fingerprinted with real CLIP embeddings "
                "and pHashes so that duplicate detection runs on genuine vectors "
                "rather than placeholders. The held-out set was constructed to be "
                "disjoint from the demonstration corpus, stratified across "
                "categories, and augmented with two synthetic degradations."),
            testing=[
                ("Corpus disjointness", "No file shared between sets", "Verified by hash"),
                ("Embedding coverage", "Every seeded complaint", "512-d vector present"),
                ("Duplicate sanity", "Same photo 15 m away", "S 0.9705, merged"),
                ("Diagram legibility", "Print at column width", "All 8 reviewed at 300 dpi"),
            ],
            deployment=(
                "The corpora and taxonomy ship as data in the repository; the "
                "bootstrap script embeds them before the server starts."),
            evidence="experiments/ and deliverables/diagrams/ — corpora and 8 UML artefacts",
        ),
    }

    for idx, (name, prn, email, _t) in enumerate(STUDENTS, start=1):
        if idx > 1:
            page_break(doc)
        # divider page
        for _ in range(5):
            p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0)
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(8)
        r = p.add_run(f"B.{idx}")
        r.font.name = "Times New Roman"; r.font.size = Pt(16); r.font.bold = True
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(18)
        r = p.add_run(name)
        r.font.name = "Times New Roman"; r.font.size = Pt(16); r.font.bold = True
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run(f"PRN: {prn}")
        r.font.name = "Times New Roman"; r.font.size = Pt(12.5); r.font.bold = True
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(modules[name])
        r.font.name = "Times New Roman"; r.font.size = Pt(12.5); r.font.bold = True
        page_break(doc)

        d = detail[name]

        h1(doc, f"B.{idx}.1  Problem Statement and Module Objectives")
        h3(doc, "Problem statement")
        body(doc, d["problem"])
        h3(doc, "Name of the student")
        body(doc, f"{name.title()}  ({prn})")
        h3(doc, "Module title")
        body(doc, modules[name])
        h3(doc, "Individual objectives (aligned with Part A)")
        for ob in d["objectives"]:
            bullet(doc, ob)
        h3(doc, "Module scope – individual perspective")
        body(doc, d["scope"])

        h1(doc, f"B.{idx}.2  Requirements, Interfaces and Dependencies")
        h3(doc, "Hardware and software requirements")
        body(doc, d["hwsw"])
        h3(doc, "Module interfaces")
        data_table(doc, None, ["Interface", "Input", "Output"],
                   d["interfaces"], widths_cm=[5.4, 5.0, 5.4], size=10)
        h3(doc, "Module dependencies")
        body(doc, "Depends on the taxonomy and corpora defined in B.4, and on the "
                  "shared design tokens and API contract agreed at the design "
                  "freeze.")

        h1(doc, f"B.{idx}.3  Module Design and Implementation")
        h3(doc, "Implementation details")
        body(doc, d["impl"])
        h3(doc, "Joint integration contribution")
        body(doc, "Architecture, review and integration were carried out jointly. "
                  "This section records primary ownership, not exclusive "
                  "contribution; every member reviewed every module before the "
                  "mid-term and end-term gates.")

        h1(doc, f"B.{idx}.4  Module Testing Strategies and Deployment")
        h3(doc, "Performance and verification evidence")
        data_table(doc, None, ["Test / activity", "Input or method", "Result"],
                   d["testing"], widths_cm=[4.6, 6.4, 4.8], size=10)
        h3(doc, "Module deployment")
        body(doc, d["deployment"])
        body(doc, f"Evidence location: {d['evidence']}.")


def outcome_mapping(doc):
    page_break(doc)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(14)
    r = p.add_run("Project to Outcome Mapping")
    r.font.name = "Times New Roman"; r.font.size = Pt(16); r.font.bold = True

    body(doc,
         "The following four individual objectives consolidate the responsibilities "
         "assigned to the team. O1–O5 refer to the project objectives in Part A, "
         "Section 3.4. Learning outcomes are intentionally left for the project "
         "guide to assign, as stipulated by the university format.")

    h2(doc, "Objectives")
    bullet(doc, "Develop the intelligence tier, the shared embedding pipeline and "
                "the evaluation methodology for a zero-shot civic-imagery system.")
    bullet(doc, "Implement a reliable, permission-controlled application tier with "
                "a server-enforced lifecycle and an auditable history.")
    bullet(doc, "Implement three role-scoped experiences with a coherent design "
                "language and live state propagation.")
    bullet(doc, "Define the civic taxonomy, construct reproducible corpora and "
                "author the design and literature artefacts.")

    table_caption(doc, "Table B.1: Project to outcome mapping")
    rows = []
    mapping = {
        "MAZIN ANSARI": "AI engine, classification and deduplication research, "
                        "priority model and evaluation harness (O1, O2, O5).",
        "PAWAN KUMAR SINGH": "Application tier, lifecycle state machine, "
                             "persistence adapter, test suite (O3, O4).",
        "AYUSH MAHAJAN": "Citizen, officer and administrator experiences, design "
                         "system, real-time client (O4).",
        "CHAITANYA PURKAR": "Civic taxonomy, demonstration and held-out corpora, "
                            "design artefact set, literature survey (O1, O5).",
    }
    for i, (name, prn, _e, _t) in enumerate(STUDENTS, start=1):
        rows.append((str(i), prn, name.title(), mapping[name], ""))
    data_table(doc, None,
               ["Sr. No.", "PRN No.", "Student name",
                "Individual project student specific objective",
                "Learning outcomes mapped (to be filled by guide)"],
               rows, widths_cm=[1.3, 2.3, 2.9, 5.3, 4.0], size=9.5,
               aligns=["c", "c", None, None, None])

    h2(doc, "Basis of the individual contribution record")
    body(doc,
         "Responsibilities follow the team allocation in Part A, Table 4.1, and "
         "were agreed at the project group formation stage and reviewed at both "
         "assessment gates. Ownership denotes primary responsibility for a module: "
         "its design, its implementation and its verification evidence. It does not "
         "denote exclusive contribution. Architecture, code review, integration and "
         "the documentation were carried out jointly, and every member can "
         "demonstrate every workflow of the system.")


if __name__ == "__main__":
    build()
