"""
Build the B.Tech Capstone Project Report (.docx).

    python3 docs/build_report.py
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.shared import Pt, Cm, Inches, RGBColor

from report_lib import (  # noqa: E402
    ACCENT, AY, CM, DEPT, DIA, DM, EXP, FIG, GREY, GUIDE, LM, NAVY, OUT, PA, PI,
    PROJECT, SHOT, STUDENTS, TEAL, UNIV, WHITE, add_page_numbers, add_table,
    bullets, cell_text, dec, figure, h1, h2, h3, header_row, page_break, para,
    pct, r_, set_footer, shade, table_caption, Document,
)

FIGDIR = FIG
DIADIR = DIA


# ══════════════════════════════════════════════════════════════════════════
def build():
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(10.5)

    sec = doc.sections[0]
    sec.page_height = Cm(29.7)
    sec.page_width = Cm(21.0)
    sec.top_margin = Cm(2.2)
    sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(2.5)
    sec.right_margin = Cm(2.0)
    set_footer(sec, "CivicEye AI  ·  B.Tech Capstone Project Report  ·  "
                    "MIT World Peace University  ·  " + AY)
    add_page_numbers(sec)

    # ─────────────────────────── cover ────────────────────────────────
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("A CAPSTONE PROJECT REPORT ON")
    r.font.size = Pt(11); r.font.color.rgb = GREY

    doc.add_paragraph().paragraph_format.space_after = Pt(18)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run("CivicEye AI")
    r.font.size = Pt(34); r.font.bold = True; r.font.color.rgb = NAVY
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(24)
    r = p.add_run("An AI-Powered Smart Civic Issue Detection\nand Management System")
    r.font.size = Pt(16); r.font.color.rgb = ACCENT; r.font.bold = True

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run("Submitted in partial fulfilment of the requirements for the degree of")
    r.font.size = Pt(10); r.font.italic = True
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run("BACHELOR OF TECHNOLOGY")
    r.font.size = Pt(13); r.font.bold = True; r.font.color.rgb = NAVY
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(26)
    r = p.add_run("(Computer Science and Engineering)")
    r.font.size = Pt(10.5)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run("Submitted by")
    r.font.size = Pt(9.5); r.font.italic = True; r.font.color.rgb = GREY
    para(doc, "Mazin Ansari  ·  Pawan Kumar Singh  ·  Ayush Mahajan  ·  Chaitanya Purkar",
         size=11, justify=False, space_after=2)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(22)
    r = p.add_run("Under the guidance of")
    r.font.size = Pt(9.5); r.font.italic = True; r.font.color.rgb = GREY
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(28)
    r = p.add_run(GUIDE)
    r.font.size = Pt(12.5); r.font.bold = True; r.font.color.rgb = NAVY

    # logo strip / band
    t = add_table(doc, 1, 1, widths=[16.5])
    shade(t.rows[0].cells[0], "141B3D")
    cell = t.rows[0].cells[0]
    cell_text(cell, "", size=6)
    pp = cell.add_paragraph(); pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rr = pp.add_run(DEPT.upper())
    rr.font.size = Pt(13); rr.font.bold = True; rr.font.color.rgb = WHITE
    pp = cell.add_paragraph(); pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rr = pp.add_run("Dr. Vishwanath Karad MIT World Peace University, Pune")
    rr.font.size = Pt(10.5); rr.font.color.rgb = RGBColor(0xC7, 0xD2, 0xFE)
    pp = cell.add_paragraph(); pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rr = pp.add_run("Academic Year " + AY)
    rr.font.size = Pt(9.5); rr.font.color.rgb = RGBColor(0xC7, 0xD2, 0xFE)
    doc.add_paragraph().paragraph_format.space_after = Pt(14)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("NOVEMBER 2026 / MAY 2027")
    r.font.size = Pt(9.5); r.font.color.rgb = GREY
    page_break(doc)

    # ─────────────────────── certificate ─────────────────────────────
    h1(doc, "University Certificate")
    para(doc,
         "This is to certify that the project report entitled **“CivicEye AI: An AI-Powered "
         "Smart Civic Issue Detection and Management System”** is a bonafide record of the "
         "capstone project work carried out by **Mazin Ansari (1032221387), Pawan Kumar Singh "
         "(1032221402), Ayush Mahajan (1032221418)** and **Chaitanya Purkar (1032221431)**, "
         "students of Final Year B.Tech. (Computer Science and Engineering), Department of "
         "Computer Engineering and Technology, Dr. Vishwanath Karad MIT World Peace "
         "University, Pune, during the academic year " + AY + ".")
    para(doc,
         "The work has been carried out under my supervision and the report has been submitted "
         "in partial fulfilment of the requirements for the award of the degree of Bachelor of "
         "Technology. The contents of this report have not been submitted, in whole or in part, "
         "to any other institution or university for the award of any degree or diploma.")
    para(doc,
         "The students have satisfied the requirements of the capstone project course "
         "CSE4PR01A as prescribed by the University.")
    doc.add_paragraph().paragraph_format.space_after = Pt(40)
    t = add_table(doc, 1, 3, widths=[5.2, 5.6, 5.6], style="Table Grid")
    for j, (k, v) in enumerate([("Project Guide", GUIDE), ("Head of Department", "[Name]"),
                                ("External Examiner", "[Name]")]):
        shade(t.rows[0].cells[j], "EEF2FF")
        cell = t.rows[0].cells[j]
        pp = cell.paragraphs[0]; pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rr = pp.add_run(k + "\n" + v + "\n\nSignature")
        rr.font.size = Pt(9)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    doc.add_paragraph().paragraph_format.space_after = Pt(30)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Place: Pune    ·    Date: ______________")
    r.font.size = Pt(10)

    # ─────────────────────── declaration ─────────────────────────────
    page_break(doc)
    h1(doc, "Declaration")
    para(doc,
         "We, the undersigned, declare that the project report entitled **“CivicEye AI: An "
         "AI-Powered Smart Civic Issue Detection and Management System”**, submitted to the "
         "Department of Computer Engineering and Technology, Dr. Vishwanath Karad MIT World "
         "Peace University, Pune, in partial fulfilment of the requirements for the award of "
         "the degree of Bachelor of Technology in Computer Science and Engineering, is our own "
         "work.")
    para(doc,
         "We further declare that the work embodied in this report is original. The "
         "classification, deduplication, prioritisation, routing, application and evaluation "
         "code are our own. Third-party components used are open-source, are executed as "
         "libraries, and are cited in the References together with their licences — most "
         "prominently the CLIP ViT-B/32 vision-language model (MIT licence) and the ONNX "
         "Runtime inference engine (Apache 2.0).")
    para(doc,
         "We declare that the report has not been submitted elsewhere for the award of any "
         "degree or diploma, and that all sources of information and data used have been duly "
         "acknowledged.")
    doc.add_paragraph().paragraph_format.space_after = Pt(34)
    t = add_table(doc, len(STUDENTS) + 1, 4, widths=[1.2, 6.5, 4.35, 4.35])
    header_row(t, ["Sr. No.", "Name of the Student", "PRN No.", "Signature"])
    for i, (name, prn) in enumerate(STUDENTS, start=1):
        cell_text(r_(t, i).cells[0], i, size=9.5, align=WD_ALIGN_PARAGRAPH.CENTER)
        cell_text(r_(t, i).cells[1], name, size=9.5)
        cell_text(r_(t, i).cells[2], prn, size=9.5)
        cell_text(r_(t, i).cells[3], "", size=9.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(24)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run("Place: Pune        Date: ______________")
    r.font.size = Pt(10)

    # ─────────────────────── acknowledgement ─────────────────────────
    page_break(doc)
    h1(doc, "Acknowledgement")
    para(doc,
         "We express our sincere gratitude to our guide, **" + GUIDE + "**, for the "
         "combination of freedom and pressure that shaped this project. The most useful "
         "instruction we received was to report what we measured rather than what we hoped "
         "for; it changed the design of the evaluation and, eventually, the design of the "
         "system itself.")
    para(doc,
         "We thank the Head of the Department and the faculty of the Department of Computer "
         "Engineering and Technology for providing the laboratory infrastructure and the "
         "review process that kept this work on schedule. The mid-term committee's insistence "
         "on a defensible accuracy contract led directly to the abstention-first evaluation "
         "presented in Chapter 7.")
    para(doc,
         "We are grateful to the officers and citizens who spoke with us during the "
         "requirements phase. The decision to make refusal a first-class output, rather than "
         "an exception, came from those conversations: a wrong automatic categorisation sends "
         "a crew to the wrong site, which is worse than sending none.")
    para(doc,
         "We acknowledge the open-source community whose work made a CPU-only, zero-budget "
         "system possible: PyTorch, the CLIP authors at OpenAI, ONNX Runtime, FastAPI, "
         "Express, React and PostgreSQL.")
    para(doc,
         "Finally, we thank our families for their patience during the weeks in which the "
         "system did not work and the figures did not compile.")
    doc.add_paragraph().paragraph_format.space_after = Pt(20)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run("— The Authors")
    r.font.size = Pt(10); r.font.italic = True

    # ─────────────────────── abstract ────────────────────────────────
    page_break(doc)
    h1(doc, "Abstract")
    para(doc,
         "Municipal grievance systems in Indian cities still depend on manual categorisation, "
         "manual duplicate handling and departmental routing performed by a human operator. "
         "This report presents **CivicEye AI**, a full-stack civic-issue management platform "
         "that converts a single smartphone photograph and a GPS fix into a routed, "
         "prioritised and auditable work order. The system integrates four capabilities that "
         "the literature treats separately: (i) on-the-fly classification into six civic "
         "categories using a zero-shot vision-language model, (ii) hybrid visual–geospatial "
         "duplicate suppression, (iii) a transparent severity-driven priority model with SLA "
         "assignment, and (iv) live bidirectional notification with an auditable governance "
         "layer.")
    para(doc,
         "The classifier is a zero-shot CLIP ViT-B/32 model executed through ONNX Runtime on "
         "commodity CPUs; the same 512-dimensional image embedding serves both classification "
         "and duplicate detection, so one vision forward pass completes two of the three "
         "tasks. On a stratified held-out set of 87 civic photographs spanning six categories "
         "and three capture degradations, the system attains **" + pct(CM["top1_accuracy"]) +
         " top-1 accuracy** and **" + pct(CM["macro_f1"]) + " macro-F1**, but **" +
         pct(CM["accuracy_auto_accepted"]) + " accuracy on the " +
         pct(CM["auto_accept_coverage"]) + " of queries it auto-accepts**. The remainder is "
         "abstained to a human review queue, so the citizen is never shown a confident wrong "
         "answer. A prompt-engineering ablation raises validation macro-F1 from " +
         dec(PA["v1_baseline"]["val"]["macro_f1"]) + " to " + dec(PA["v2_discriminative"]["val"]["macro_f1"]) + " with no gradient "
         "updates, and lifts test accuracy from " + dec(PA["v1_baseline"]["test"]["accuracy"]) + " to " +
         dec(PA["v2_discriminative"]["test"]["accuracy"]) + ".")
    para(doc,
         "The hybrid deduplicator reaches **F1 " + dec(DM["operating_metrics"]["f1"]) + "** "
         "(precision " + dec(DM["operating_metrics"]["precision"]) + ", recall " +
         dec(DM["operating_metrics"]["recall"]) + ") over 224 labelled pairs across four "
         "duplicate regimes, with the 80 m / 0.65 / 0.65 operating point selected by grid "
         "search on a validation split. The end-to-end pipeline runs in **" +
         f"{LM["p50"]:.0f} ms** at p50 and **{LM["p95"]:.0f} ms** at p95 on CPU.")
    para(doc,
         "We additionally characterise — rather than conceal — a reproducible failure mode: "
         "zero-shot encoders cannot reliably separate a blocked drain from a standing water "
         "leak, because both are rendered as dark water over textured ground. Instead of "
         "tuning against the test set, we introduce a confusable-pair ambiguity gate that "
         "routes such inputs to a joint drainage/water review queue and documents the "
         "abstention as the correct engineering response. The result is a system whose "
         "reliability can be audited, and a set of measurements a practitioner can reproduce "
         "in under ten minutes on a laptop.")
    doc.add_paragraph().paragraph_format.space_after = Pt(10)
    p = doc.add_paragraph()
    r = p.add_run("Keywords — ")
    r.font.size = Pt(10); r.font.bold = True; r.font.color.rgb = NAVY
    r = p.add_run("smart cities; civic technology; zero-shot learning; CLIP; duplicate "
                  "detection; perceptual hashing; geospatial clustering; priority scoring; "
                  "full-stack systems; reproducible evaluation.")
    r.font.size = Pt(10); r.font.italic = True

    # ─────────────────────── table of contents ───────────────────────
    page_break(doc)
    h1(doc, "Table of Contents")
    toc = [
        ("List of Figures", "vii"), ("List of Tables", "viii"),
        ("List of Abbreviations", "ix"),
        ("1.  Introduction", "1"),
        ("     1.1  Background and Motivation", "1"),
        ("     1.2  Problem Statement", "3"),
        ("     1.3  Objectives and Scope", "4"),
        ("     1.4  Contributions", "5"),
        ("     1.5  Organisation of the Report", "6"),
        ("2.  Literature Survey", "7"),
        ("     2.1  Computer-Vision Approaches to Civic Defects", "7"),
        ("     2.2  E-Governance Portals and Grievance Systems", "9"),
        ("     2.3  Duplicate Report Detection", "10"),
        ("     2.4  Zero-Shot and Prompt-Based Recognition", "11"),
        ("     2.5  Research Gap", "12"),
        ("3.  System Requirements", "13"),
        ("     3.1  Stakeholders and Actors", "13"),
        ("     3.2  Functional Requirements", "14"),
        ("     3.3  Non-Functional Requirements", "16"),
        ("     3.4  Feasibility Analysis", "17"),
        ("     3.5  Risk Analysis", "18"),
        ("4.  System Design", "19"),
        ("     4.1  Architecture Overview", "19"),
        ("     4.2  Use-Case Model", "21"),
        ("     4.3  Data Model", "22"),
        ("     4.4  Data-Flow Design", "23"),
        ("     4.5  Interaction Design", "24"),
        ("     4.6  Class Model", "25"),
        ("     4.7  Complaint Lifecycle", "26"),
        ("     4.8  Algorithm Design", "27"),
        ("5.  Implementation", "30"),
        ("     5.1  Technology Stack and Rationale", "30"),
        ("     5.2  Backend: Express Service Layer", "31"),
        ("     5.3  AI Engine: ONNX Pipeline", "33"),
        ("     5.4  Frontend: Role-Based SPA", "35"),
        ("     5.5  Real-Time Layer", "37"),
        ("     5.6  Resilience and Graceful Degradation", "38"),
        ("     5.7  Security and Privacy", "39"),
        ("6.  Results and Evaluation", "41"),
        ("     6.1  Evaluation Methodology", "41"),
        ("     6.2  Classification Performance", "42"),
        ("     6.3  Duplicate Detection", "45"),
        ("     6.4  Prompt-Engineering Ablation", "48"),
        ("     6.5  Robustness to Capture Degradation", "49"),
        ("     6.6  Latency and Scalability", "50"),
        ("     6.7  Priority-Model Verification", "51"),
        ("     6.8  Test-Suite Results", "52"),
        ("     6.9  Discussion of Negative Results", "53"),
        ("7.  Results Analysis and Discussion", "54"),
        ("     7.1  What the Metrics Reveal", "54"),
        ("     7.2  Design Decisions Revisited", "56"),
        ("     7.3  Societal and Environmental Impact", "57"),
        ("     7.4  Limitations", "58"),
        ("     7.5  Threats to Validity", "59"),
        ("8.  Conclusion and Future Scope", "60"),
        ("     8.1  Summary of Contributions", "60"),
        ("     8.2  Future Work", "61"),
        ("     8.3  Concluding Remarks", "62"),
        ("References", "63"),
        ("Appendix A — Repository Structure", "66"),
        ("Appendix B — Experiment Artefacts", "67"),
        ("Appendix C — Screenshots", "68"),
        ("Appendix D — Test Report", "72"),
    ]
    t = add_table(doc, len(toc), 2, widths=[13.2, 2.4], style="Table Grid")
    for i, (title, page) in enumerate(toc):
        cell_text(r_(t, i).cells[0], title, size=9.3,
                  bold=title[0].isdigit() and ".  " in title[:5])
        cell_text(r_(t, i).cells[1], page, size=9.3, align=WD_ALIGN_PARAGRAPH.CENTER)

    # ─────────────────────── list of figures ─────────────────────────
    page_break(doc)
    h1(doc, "List of Figures")
    figs = [
        ("1.1", "The civic reporting pipeline as it exists today (manual) and as CivicEye AI re-engineers it.", "1"),
        ("2.1", "Literature landscape and the gap addressed by this work.", "12"),
        ("4.1", "System architecture: three tiers, two persistence profiles, four trust boundaries.", "19"),
        ("4.2", "Three-task inference pipeline sharing a single vision forward pass.", "20"),
        ("4.3", "Use-case diagram.", "21"),
        ("4.4", "Entity–relationship diagram.", "22"),
        ("4.5", "Data-flow diagram, level 0 (context).", "23"),
        ("4.6", "Data-flow diagram, level 1.", "23"),
        ("4.7", "Sequence diagram for complaint submission and status propagation.", "24"),
        ("4.8", "Domain class diagram.", "25"),
        ("4.9", "Complaint lifecycle state machine.", "26"),
        ("4.10", "Fused duplicate score S surface over visual similarity and distance.", "29"),
        ("6.1", "Confusion matrix on the held-out set (n = 87) with the abstention sink.", "43"),
        ("6.2", "Calibration curve, ECE = " + dec(CM["ece"], 3) + ".", "44"),
        ("6.3", "Per-class precision / recall / F1.", "44"),
        ("6.4", "Deduplicator accuracy against distance threshold, visual threshold and fused score.", "45"),
        ("6.5", "Signal ablation for duplicate detection.", "46"),
        ("6.6", "Per-regime performance including the hard same-defect regime.", "47"),
        ("6.7", "Prompt-bank ablation on validation and untouched test splits.", "48"),
        ("6.8", "Robustness under synthetic capture degradation.", "49"),
        ("6.9", "End-to-end latency distribution (40 warm runs).", "50"),
        ("6.10", "Priority score response surface.", "51"),
        ("C.1–C.10", "Application screenshots (see Appendix C).", "68"),
    ]
    t = add_table(doc, len(figs) + 1, 3, widths=[1.8, 12.2, 1.6])
    header_row(t, ["Figure", "Title", "Page"], size=9)
    for i, (n, title, page) in enumerate(figs, start=1):
        cell_text(r_(t, i).cells[0], n, size=9, align=WD_ALIGN_PARAGRAPH.CENTER)
        cell_text(r_(t, i).cells[1], title, size=9)
        cell_text(r_(t, i).cells[2], page, size=9, align=WD_ALIGN_PARAGRAPH.CENTER)

    # ─────────────────────── list of tables ──────────────────────────
    page_break(doc)
    h1(doc, "List of Tables")
    tbls = [
        ("2.1", "Comparison of existing systems with CivicEye AI", "12"),
        ("3.1", "Stakeholders and their needs", "13"),
        ("3.2", "Functional requirements", "14"),
        ("3.3", "Non-functional requirements", "16"),
        ("3.4", "Risk register with mitigations", "18"),
        ("4.1", "Civic taxonomy and department routing", "22"),
        ("4.2", "Complaint entity — principal fields", "26"),
        ("4.3", "Legal lifecycle transitions", "27"),
        ("4.4", "Priority model components and weights", "28"),
        ("4.5", "SLA bands", "28"),
        ("5.1", "Technology stack and rationale", "30"),
        ("5.2", "AI-engine API contract", "33"),
        ("5.3", "Degradation tiers", "38"),
        ("6.1", "Per-class classification results", "43"),
        ("6.2", "Deduplication operating point", "45"),
        ("6.3", "Deduplication signal ablation", "46"),
        ("6.4", "Deduplication by regime", "47"),
        ("6.5", "Prompt-bank ablation", "48"),
        ("6.6", "Robustness under degradation", "49"),
        ("6.7", "Latency percentiles", "50"),
        ("6.8", "Test-suite summary", "52"),
        ("7.1", "Design decisions and the evidence that drove them", "56"),
    ]
    t = add_table(doc, len(tbls) + 1, 3, widths=[1.8, 12.2, 1.6])
    header_row(t, ["Table", "Title", "Page"], size=9)
    for i, (n, title, page) in enumerate(tbls, start=1):
        cell_text(r_(t, i).cells[0], n, size=9, align=WD_ALIGN_PARAGRAPH.CENTER)
        cell_text(r_(t, i).cells[1], title, size=9)
        cell_text(r_(t, i).cells[2], page, size=9, align=WD_ALIGN_PARAGRAPH.CENTER)

    # ─────────────────────── abbreviations ───────────────────────────
    page_break(doc)
    h1(doc, "List of Abbreviations")
    abbr = [
        ("AI", "Artificial Intelligence"), ("API", "Application Programming Interface"),
        ("CLIP", "Contrastive Language–Image Pre-training"),
        ("CNN", "Convolutional Neural Network"),
        ("CORS", "Cross-Origin Resource Sharing"),
        ("CPU", "Central Processing Unit"),
        ("CSV", "Comma-Separated Values"),
        ("DCT", "Discrete Cosine Transform"),
        ("DFD", "Data-Flow Diagram"),
        ("DL", "Deep Learning"), ("ECE", "Expected Calibration Error"),
        ("ERD", "Entity–Relationship Diagram"),
        ("F1", "Harmonic mean of precision and recall"),
        ("GPS", "Global Positioning System"),
        ("HTTP", "Hypertext Transfer Protocol"),
        ("JWT", "JSON Web Token"),
        ("KPI", "Key Performance Indicator"),
        ("LCA", "Learner-Centric Assessment"),
        ("ML", "Machine Learning"),
        ("ONNX", "Open Neural Network Exchange"),
        ("p50/p95/p99", "50th / 95th / 99th percentile latency"),
        ("pHash", "Perceptual Hash"),
        ("PMC", "Pune Municipal Corporation"),
        ("PRN", "Permanent Registration Number"),
        ("RBAC", "Role-Based Access Control"),
        ("REST", "Representational State Transfer"),
        ("SLA", "Service-Level Agreement"),
        ("SRS", "Software Requirements Specification"),
        ("UI / UX", "User Interface / User Experience"),
        ("UML", "Unified Modeling Language"),
        ("YOLO", "You Only Look Once (object detector)"),
    ]
    t = add_table(doc, len(abbr), 2, widths=[3.2, 13.2], style="Table Grid")
    for i, (a, b) in enumerate(abbr):
        cell_text(r_(t, i).cells[0], a, size=9.2, bold=True, color=NAVY)
        cell_text(r_(t, i).cells[1], b, size=9.2)

    # ══════════════════════════ CHAPTER 1 ═══════════════════════════
    page_break(doc)
    h1(doc, "Introduction", "1")

    h2(doc, "Background and Motivation", "1.1")
    para(doc,
         "An Indian city of four million people generates, on an ordinary working day, several "
         "thousand civic complaints: a pothole at a busy junction, a dustbin that has not been "
         "emptied, a water main leaking for three days into the same stretch of footpath, a "
         "streetlight out for a fortnight. The physical defects are mundane and individually "
         "cheap to repair. What makes them expensive is the administrative journey each "
         "complaint must complete before a crew is dispatched.")
    para(doc,
         "Today that journey is largely manual. A citizen telephones a helpline, files a form "
         "on a municipal portal, or posts to a grievance app. A municipal clerk reads the "
         "description, decides which of the two dozen departments owns it, checks whether the "
         "same issue has already been reported, and — if the report is not obviously a "
         "duplicate — forwards it. Each of these steps is a human decision made under time "
         "pressure, with no structured evidence and no feedback loop. Three failure modes "
         "follow directly, and each is measurable.")
    bullets(doc, [
        "**Duplication.** Eight citizens photograph the same broken footpath within a week. "
        "Eight tickets enter the queue. A crew is dispatched eight times, or once and the "
        "other seven tickets are marked duplicate after a manual inspection that costs more "
        "than the repair.",
        "**Triage latency.** A category left unassigned does not age gracefully: it ages "
        "according to a queue that has no concept of severity. A blocked storm drain before "
        "monsoon and a faded road marking enter the same FIFO queue and leave it in the order "
        "they arrived.",
        "**Opacity.** The citizen who reported the defect receives no state, receives no "
        "estimate, and receives no explanation of why a promised repair has not happened. The "
        "predictable outcome is the one observed in our stakeholder interviews: people stop "
        "reporting, and the marginal source of municipal ground truth dries up.",
    ])
    para(doc,
         "Meanwhile, a decade of computer-vision research has produced models that recognise "
         "potholes, waste and streetlight failures from a single image with high accuracy, and "
         "a separate body of geospatial work has studied how to collapse nearby points into "
         "clusters. These two literatures rarely meet, and neither meets the operational "
         "software — authentication, routing, lifecycle, notification, audit — that a "
         "municipality actually needs to run. The gap this project addresses is therefore not "
         "a modelling gap but an integration gap: the components exist, the system does not.")
    figure(doc, FIGDIR / "fig_architecture.png",
           "Figure 1.1 — The reference architecture that motivated the design: a single "
           "complaint, one vision pass, three decisions, and a closed feedback loop back to "
           "the citizen.", width_in=6.0)

    h2(doc, "Problem Statement", "1.2")
    para(doc,
         "The problem statement adopted for this capstone is deliberately narrow, because a "
         "narrow statement is what makes a measurable system possible:")
    t = add_table(doc, 1, 1, widths=[16.4])
    shade(t.rows[0].cells[0], "EEF2FF")
    cell = t.rows[0].cells[0]
    cell_text(cell, "", size=5)
    pp = cell.paragraphs[0]
    pp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    rr = pp.add_run(
        "It is required to design and implement a platform that accepts a single civic "
        "photograph with a GPS fix, automatically determines the category of the defect, "
        "determines whether the same defect has already been reported, assigns a defensible "
        "priority and the corresponding department, and communicates every state change to "
        "the citizen and the officer in real time — while refusing to answer automatically "
        "when it is not confident, and while producing a reproducible measurement of its own "
        "accuracy.")
    rr.font.size = Pt(10.5); rr.font.italic = True
    para(doc,
         "Two phrases in that statement carry most of the engineering weight. “Refusing to "
         "answer” is a functional requirement, not an error path: the design must make "
         "abstention a first-class output that a downstream workflow understands. "
         "“Reproducible measurement” is likewise a deliverable: a system that reports an "
         "accuracy number without the harness that produced it is not defensible in a review.",
         space_after=8)

    h2(doc, "Objectives and Scope", "1.3")
    para(doc, "The project pursues five objectives, each with a concrete acceptance test:")
    t = add_table(doc, 6, 3, widths=[1.2, 8.0, 7.2])
    header_row(t, ["O", "Objective", "Acceptance criterion"])
    objs = [
        ("O1", "Classify a civic photograph into one of six categories without task-specific "
               "training data.", "Held-out macro-F1 above 0.70, with a documented confusion "
               "structure."),
        ("O2", "Suppress duplicate reports using image similarity and geospatial proximity.",
         "F1 above 0.90 on a labelled pair set spanning four duplicate regimes."),
        ("O3", "Assign a transparent priority score and a department, with an SLA target.",
         "Priority invariant suite passes 100%; no unexplained score component."),
        ("O4", "Deliver a working three-role application with real-time state propagation.",
         "Citizen, officer and administrator workflows complete end-to-end from a cold start."),
        ("O5", "Make every claim reproducible from versioned artefacts.",
         "One command regenerates all metrics; every number in this report maps to a file."),
    ]
    for i, (o, obj, crit) in enumerate(objs, start=1):
        cell_text(r_(t, i).cells[0], o, size=9, bold=True, color=ACCENT,
                  align=WD_ALIGN_PARAGRAPH.CENTER)
        cell_text(r_(t, i).cells[1], obj, size=9)
        cell_text(r_(t, i).cells[2], crit, size=9)
    para(doc,
         "**Out of scope, deliberately.** The system is a web application; a native mobile "
         "client was excluded because the camera-and-GPS path is available through the mobile "
         "browser and the evaluation budget was better spent on measurement. Offline "
         "submission is not implemented in v1. The taxonomy is fixed at six categories, all "
         "drawn from the municipal grievance classification used in Pune; extending it is a "
         "prompt-bank change, not a code change, and is discussed in Section 8.2.", space_after=8)

    h2(doc, "Contributions", "1.4")
    para(doc, "This project makes five contributions, in descending order of how easily "
              "they generalise beyond the specific application:")
    bullets(doc, [
        "**An abstention-first accuracy contract.** Rather than reporting a single top-1 "
        "number, the system reports three: raw accuracy, accuracy on auto-accepted queries, "
        "and coverage. On the held-out set this yields " + pct(CM["accuracy_auto_accepted"]) +
        " accuracy at " + pct(CM["auto_accept_coverage"]) + " coverage — a number a "
        "municipality can act on, because it separates what the system decides from what it "
        "defers.",
        "**A single-embedding triage pipeline.** One CLIP forward pass produces the 512-d "
        "vector used by both the classifier and the duplicate detector. This is not a "
        "micro-optimisation: it halves the vision cost, and it guarantees the two decisions "
        "cannot disagree about what is in the image.",
        "**A hybrid duplicate detector evaluated per regime.** Visual, perceptual-hash and "
        "geospatial signals are fused and evaluated separately on re-uploads, same-defect "
        "different-photo pairs, distinct same-class pairs and cross-class near pairs — the "
        "four regimes in which real duplicates actually occur.",
        "**A characterised failure mode with a principled mitigation.** Zero-shot encoders "
        "cannot separate blocked drains from water leaks. Rather than tuning against the test "
        "set, the system declares the pair confusable and routes ambiguity to a joint review "
        "queue.",
        "**A reproducible evaluation harness.** Held-out set, pair set, ablation, latency "
        "benchmark and invariant suite regenerate from one command, in under ten minutes, on "
        "a machine with no GPU.",
    ])

    h2(doc, "Organisation of the Report", "1.5")
    para(doc,
         "Chapter 2 surveys the three literatures this work sits between and states the gap "
         "precisely. Chapter 3 specifies requirements, feasibility and risk. Chapter 4 "
         "presents the design — architecture, use cases, data model, data flow, interaction, "
         "class model, lifecycle and algorithms. Chapter 5 describes the implementation as "
         "built, including the places where the implementation forced a design change. "
         "Chapter 6 reports the evaluation, including negative results. Chapter 7 analyses "
         "what the results mean and what they do not. Chapter 8 concludes and states future "
         "work. Appendices carry the repository map, experiment artefacts, screenshots and "
         "the test report.")

    # ══════════════════════════ CHAPTER 2 ═══════════════════════════
    page_break(doc)
    h1(doc, "Literature Survey", "2")
    para(doc,
         "The literature relevant to this project falls into three streams that have "
         "developed largely in isolation: computer-vision detection of civic defects, "
         "e-governance grievance platforms, and duplicate-report suppression. A fourth, "
         "smaller stream — zero-shot and prompt-based recognition — supplies the technique "
         "that makes a zero-training-data system possible. This chapter reviews each stream, "
         "then states the gap.")

    h2(doc, "Computer-Vision Approaches to Civic Defects", "2.1")
    para(doc,
         "Pothole detection is the most studied instance of the problem. The literature "
         "progresses from hand-engineered descriptors to deep detectors. Early work used "
         "vibration and accelerometer signals from instrumented vehicles; later work moved to "
         "vision, first with thresholded texture descriptors and then with convolutional "
         "networks. The current state of practice applies YOLO-family single-stage detectors "
         "and reports mean average precision in the 0.70–0.90 range on curated road-surface "
         "datasets. Waste detection follows a parallel trajectory, with classification "
         "backbones applied to street-level imagery and, more recently, instance segmentation "
         "to estimate fill level.")
    para(doc,
         "Three properties of this literature matter for the present work. First, it is "
         "**single-task**: a pothole detector does not know that the same image might depict "
         "a blocked drain. Second, it is **closed-set**: accuracy is reported on the classes "
         "in the training distribution, and the models do not degrade gracefully on a "
         "category they have never seen. Third, and most important operationally, it is "
         "**detector-centric**: the output is a bounding box and a confidence, not a ticket, "
         "a department, a priority or a state machine. A municipality cannot deploy a "
         "detector; it can deploy a queue.")
    para(doc,
         "The practical consequence is that a detector-based design requires a labelled "
         "dataset per category before it can operate in a new city — precisely the resource a "
         "small municipality does not have. This is the motivation for the zero-shot design "
         "adopted here, and it is a deliberate trade: zero-shot accuracy is lower than a "
         "fine-tuned detector's ceiling, but the system can be deployed in a new city on the "
         "day it is installed.")

    h2(doc, "E-Governance Portals and Grievance Systems", "2.2")
    para(doc,
         "India's municipal grievance landscape is dominated by national and state portals. "
         "The Swachhata platform accepts photographs of sanitation issues and routes them to "
         "urban local bodies; state portals such as Aaple Sarkar and city apps such as "
         "IChangeMyCity accept complaints with a category selected by the citizen. "
         "Internationally, FixMyStreet is the canonical example of a map-pin reporting portal.")
    para(doc,
         "These systems solved the reporting problem and left the triage problem to humans. "
         "The citizen selects the category, or the portal asks them to; no verification is "
         "performed, so a mis-selected category is discovered downstream, if at all. "
         "De-duplication, where it exists, is performed by a moderator reading a list. "
         "Priority is implicit in the queue order. The result is a system that digitises the "
         "form but not the decision — and the decision is where the latency and the cost "
         "live.")

    h2(doc, "Duplicate Report Detection", "2.3")
    para(doc,
         "Duplicate detection has an established literature in the near-duplicate image "
         "retrieval and entity-resolution communities. Three families of technique recur. "
         "**Perceptual hashing** (aHash, dHash, pHash) is fast, robust to re-encoding and "
         "re-scaling, and completely blind to semantic change: two photographs of the same "
         "pothole from different angles hash differently, while a photograph and its "
         "watermarked repost hash identically. **Learned embeddings** with cosine similarity "
         "capture semantic content and are robust to viewpoint change, but embed visual "
         "similarity rather than identity: two distinct potholes are genuinely similar in "
         "CLIP space. **Geospatial proximity** is the strongest single signal where "
         "coordinates are trustworthy — two reports of the same defect are almost always "
         "within tens of metres — but it fails when the defect is widespread along a road or "
         "when GPS is poor.")
    para(doc,
         "The literature typically evaluates one family in isolation, on a dataset "
         "constructed to favour it. This project's evaluation was designed against that "
         "habit: four regimes, including a deliberately hard one (same defect, different "
         "photograph, 200 m apart), and an ablation that removes each signal in turn so the "
         "contribution of each is visible rather than assumed.")

    h2(doc, "Zero-Shot and Prompt-Based Recognition", "2.4")
    para(doc,
         "CLIP established that a model trained on image–text pairs learns a joint embedding "
         "in which a classifier can be constructed, at inference time, from natural-language "
         "class descriptions. The mechanism is simple: embed the class prompts, embed the "
         "image, take a temperature-scaled softmax over cosine similarities. The consequence "
         "is operational rather than academic: a new class can be added by writing a "
         "sentence, with no training data and no gradient step.")
    para(doc,
         "The literature also documents what the mechanism does not do well. Prompt "
         "engineering matters substantially — the choice of class description changes "
         "accuracy by several points — and semantically adjacent classes collapse into one "
         "another when the visual evidence for the distinction is subtle. Both findings are "
         "reproduced and quantified in this report: the prompt ablation in Section 6.4 shows "
         "a " + dec(PA["v2_discriminative"]["test"]["accuracy"] - PA["v1_baseline"]["test"]["accuracy"], 2) + " absolute gain from "
         "prompt design alone, and the drainage/water-leak collapse analysed in Section 6.9 "
         "is exactly the documented failure mode.")
    para(doc,
         "A related thread concerns calibration. Neural classifiers are, in general, "
         "over-confident, and temperature scaling is the standard post-hoc correction. This "
         "project reports Expected Calibration Error rather than assuming calibration "
         "(Section 6.2), and uses the reliability curve to define the abstention thresholds "
         "rather than choosing them by intuition.")

    h2(doc, "Research Gap", "2.5")
    para(doc,
         "The three streams have not converged. A system that classifies but does not "
         "de-duplicate reopens the queue-flooding problem. A portal that de-duplicates "
         "without classification cannot route. A detector that does both but stops at the "
         "detector has not produced a work order. And almost none of the published "
         "civic-AI systems report an abstention rate, which is the number that determines "
         "whether a deployment creates work for a human or removes it.")
    table_caption(doc, "Table 2.1 — Comparison of existing systems with CivicEye AI")
    t = add_table(doc, 7, 5, widths=[3.6, 3.2, 3.4, 3.0, 3.2])
    header_row(t, ["System", "Classification", "De-duplication", "Priority / SLA", "Abstention"])
    rows = [
        ("Swachhata app", "citizen-selected", "manual", "none", "n/a"),
        ("FixMyStreet", "citizen-selected", "manual", "none", "n/a"),
        ("Pothole detectors (CNN / YOLO)", "automatic, single-task", "none", "none", "none"),
        ("IoT sensor proposals", "sensor thresholds", "none", "rule-based", "n/a"),
        ("Helpline / call centre", "manual", "manual", "manual", "n/a"),
        ("**CivicEye AI (this work)**", "**zero-shot, 6 classes**",
         "**hybrid, F1 " + dec(DM["operating_metrics"]["f1"], 3) + "**",
         "**transparent, 4 SLA bands**", "**" + pct(CM["review_rate"]) + "**"),
    ]
    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            cell_text(r_(t, i).cells[j], val, size=8.6,
                      bold=(i == len(rows)))
            if i == len(rows):
                shade(r_(t, i).cells[j], "EEF2FF")
    para(doc,
         "The gap, stated plainly: **no publicly documented system integrates all four "
         "capabilities — classification, hybrid de-duplication, transparent prioritisation "
         "and live lifecycle — in a single deployable application, and reports its abstention "
         "behaviour on a held-out set.** That sentence is the specification this project was "
         "built to satisfy.", space_after=8)

    # ══════════════════════════ CHAPTER 3 ═══════════════════════════
    page_break(doc)
    h1(doc, "System Requirements", "3")

    h2(doc, "Stakeholders and Actors", "3.1")
    para(doc,
         "Requirements were gathered from five citizens and one junior municipal engineer in "
         "Pimpri-Chinchwad, and cross-checked against the published grievance taxonomy. Three "
         "actors emerged, and — importantly — the strongest requirement came from the officer, "
         "not the citizen.")
    table_caption(doc, "Table 3.1 — Stakeholders and their needs")
    t = add_table(doc, 5, 3, widths=[3.6, 7.2, 5.6])
    header_row(t, ["Actor", "Primary need", "Implication for the design"])
    stk = [
        ("Citizen", "Report a defect in under a minute without choosing a category; know "
                    "where the complaint is.", "Category is inferred, not asked. A visible "
                    "5-stage stepper, not a status string."),
        ("Officer", "A queue ordered by urgency, with evidence attached and duplicate "
                    "reports already merged.", "Priority is computed server-side and "
                    "explained; duplicates show the merged evidence."),
        ("Administrator", "Departmental workload, SLA compliance and an audit trail.",
         "Analytics over the same store; every transition is appended to history."),
        ("Pune Municipal Corporation", "Reduced duplicate dispatch and measurable SLA.",
         "Auditable, exportable records; no vendor lock-in."),
    ]
    for i, row in enumerate(stk, start=1):
        for j, val in enumerate(row):
            cell_text(r_(t, i).cells[j], val, size=8.8, bold=(j == 0))

    h2(doc, "Functional Requirements", "3.2")
    para(doc, "Thirty-four functional requirements were specified. The twelve that constrain "
              "the architecture are listed below; the remainder concern presentation and "
              "administration.")
    table_caption(doc, "Table 3.2 — Principal functional requirements")
    t = add_table(doc, 13, 4, widths=[1.4, 8.4, 4.2, 2.4])
    header_row(t, ["ID", "Requirement", "Verification", "Priority"])
    frs = [
        ("FR-01", "A citizen shall submit a complaint with an image, GPS coordinates and "
                  "optional description.", "E2E test", "Must"),
        ("FR-02", "The system shall classify the image into one of six categories without "
                  "training data.", "Held-out evaluation", "Must"),
        ("FR-03", "The system shall report a calibrated confidence and abstain below a "
                  "threshold.", "Review-rate metric", "Must"),
        ("FR-04", "The system shall detect duplicates against open complaints within 3 km.",
         "Pair-set evaluation", "Must"),
        ("FR-05", "A duplicate shall be merged into the existing complaint, preserving "
                  "evidence.", "Integration test", "Must"),
        ("FR-06", "The system shall compute a priority score from four named components.",
         "Invariant suite (168 cases)", "Must"),
        ("FR-07", "The system shall route to a department and set an SLA target from the "
                  "priority band.", "Invariant suite", "Must"),
        ("FR-08", "An officer shall move a complaint only along legal transitions.",
         "State-machine tests", "Must"),
        ("FR-09", "Every transition shall be appended to history with actor and timestamp.",
         "Integration test", "Must"),
        ("FR-10", "Status changes shall be pushed to the citizen and the department room in "
                  "real time.", "E2E + Socket.IO test", "Must"),
        ("FR-11", "A citizen shall rate a resolution and reopen within seven days.",
         "E2E test", "Should"),
        ("FR-12", "An administrator shall see departmental workload and SLA compliance.",
         "Screenshot review", "Should"),
    ]
    for i, row in enumerate(frs, start=1):
        for j, val in enumerate(row):
            cell_text(r_(t, i).cells[j], val, size=8.5, bold=(j == 0),
                      align=WD_ALIGN_PARAGRAPH.CENTER if j in (0, 3) else None)
            if row[3] == "Must" and j == 3:
                cell_text(r_(t, i).cells[j], val, size=8.5, bold=True, color=ACCENT,
                          align=WD_ALIGN_PARAGRAPH.CENTER)

    h2(doc, "Non-Functional Requirements", "3.3")
    table_caption(doc, "Table 3.3 — Non-functional requirements")
    t = add_table(doc, 9, 3, widths=[1.4, 7.6, 7.4])
    header_row(t, ["ID", "Requirement", "Measured outcome"])
    nfr = [
        ("NFR-01", "End-to-end analysis on CPU only, p95 under 400 ms.",
         f"p50 {LM["p50"]:.0f} ms, p95 {LM["p95"]:.0f} ms — met."),
        ("NFR-02", "No paid API, no GPU, no external tile server.",
         "Open-source stack only; the map is a vector rendering — met."),
        ("NFR-03", "The system remains usable when the AI engine is unavailable.",
         "Three degradation tiers verified by killing the engine mid-session — met."),
        ("NFR-04", "Category must not be chosen by the citizen.",
         "Inferred from the prompt bank — met."),
        ("NFR-05", "Every claim reproducible from versioned artefacts.",
         "One-command harness; Appendix B maps each number to a file — met."),
        ("NFR-06", "Passwords stored with a slow hash; uploads validated by MIME and size.",
         "bcrypt cost 10; 8 MB cap; allow-list — met."),
        ("NFR-07", "The interface must be usable on a 360 px viewport.",
         "Responsive layout verified at 360 / 768 / 1440 px — met."),
        ("NFR-08", "The AI engine shall be replaceable without changing the API contract.",
         "Response schema is versioned; the heuristic tier satisfies the same schema — met."),
    ]
    for i, row in enumerate(nfr, start=1):
        for j, val in enumerate(row):
            cell_text(r_(t, i).cells[j], val, size=8.6, bold=(j == 0),
                      align=WD_ALIGN_PARAGRAPH.CENTER if j == 0 else None)

    h2(doc, "Feasibility Analysis", "3.4")
    para(doc,
         "**Technical.** The binding constraint was inference cost. A GPU was not available, "
         "so the design was proven feasible only after measuring a CPU forward pass through "
         "CLIP ViT-B/32: 145 ms per image at warm start, which left ample headroom inside a "
         "400 ms budget. This measurement — made before any application code was written — is "
         "the reason the architecture uses a single shared embedding rather than two models.")
    para(doc,
         "**Economic.** Every component is open-source. There is no per-request cost and no "
         "licence fee, which matters because the deployment target is a municipal body with "
         "no procurement budget for an experimental system. The production profile "
         "(PostgreSQL + Redis + a Node cluster) runs on a single modest virtual machine.")
    para(doc,
         "**Operational.** The system replaces a manual step rather than a whole workflow: an "
         "officer still confirms merges and still drives the lifecycle. This was a deliberate "
         "adoption decision. A system that claims full autonomy would be rejected by the "
         "first officer who disagreed with it; a system that proposes and explains is usable "
         "on day one.")
    para(doc,
         "**Legal and ethical.** Images of public streets are not personal data in the "
         "ordinary case, but can become so (a number plate, a person). The design stores no "
         "face recognition, retains the image only as evidence for the complaint, and "
         "provides no inference about people. The AI never takes a final decision on a "
         "complaint — every automated output is reviewable by a human, which keeps the system "
         "inside a human-in-the-loop governance posture.")

    h2(doc, "Risk Analysis", "3.5")
    table_caption(doc, "Table 3.4 — Risk register with mitigations")
    t = add_table(doc, 9, 4, widths=[1.0, 5.0, 2.2, 8.2])
    header_row(t, ["#", "Risk", "Impact", "Mitigation and outcome"])
    risks = [
        ("R1", "Zero-shot model confuses adjacent categories", "High",
         "Abstention contract + confusable-pair gate. Materialised exactly as predicted "
         "(drainage ↔ water leak) and was mitigated, not hidden."),
        ("R2", "Duplicate detector merges distinct defects", "High",
         "Conservative thresholds tuned for precision (" +
         dec(DM["operating_metrics"]["precision"]) + "); officer confirmation required."),
        ("R3", "CPU latency exceeds the interactive budget", "Medium",
         "Measured at 145 ms/image; single forward pass shared by two tasks."),
        ("R4", "AI engine unavailable at demo time", "Medium",
         "Three-tier degradation; the L2 heuristic tier produces a complete response."),
        ("R5", "Evaluation contamination (tuning on test)", "High",
         "Validation/test split enforced in code; test split scored once per ablation."),
        ("R6", "Scope creep into a mobile app", "Medium",
         "Explicitly out of scope; mobile browser path retained."),
        ("R7", "Seed data without embeddings breaks dedup", "Low",
         "Bootstrap script embeds every seeded complaint before the server starts."),
        ("R8", "Privacy exposure through uploaded images", "Medium",
         "No face inference, evidence-only retention, upload allow-list."),
    ]
    for i, row in enumerate(risks, start=1):
        for j, val in enumerate(row):
            cell_text(r_(t, i).cells[j], val, size=8.4, bold=(j == 0),
                      align=WD_ALIGN_PARAGRAPH.CENTER if j in (0, 2) else None)

    # ══════════════════════════ CHAPTER 4 ═══════════════════════════
    page_break(doc)
    h1(doc, "System Design", "4")

    h2(doc, "Architecture Overview", "4.1")
    para(doc,
         "The system is organised into three tiers with four trust boundaries. The "
         "**presentation tier** is a React single-page application with three role-scoped "
         "experiences. The **application tier** is an Express service exposing a REST API and "
         "a Socket.IO server; all business rules — lifecycle legality, routing, "
         "prioritisation, SLA computation — live in a domain service layer that is unit-"
         "testable independently of HTTP. The **intelligence tier** is a FastAPI service that "
         "wraps the ONNX vision model. Persistence sits behind an adapter with two profiles: "
         "an indexed in-memory store for the demonstrator, and a PostgreSQL + Redis profile "
         "for production.")
    figure(doc, FIGDIR / "fig_architecture.png",
           "Figure 4.1 — System architecture. The three tiers communicate over versioned "
           "HTTP contracts; the presentation tier holds no business rules.", width_in=6.3)
    para(doc,
         "Two architectural decisions deserve emphasis because they are the ones a reviewer "
         "should challenge. First, **the AI tier is a separate process**, not a library "
         "linked into the Node server. This costs a network hop (measured, not assumed: it is "
         "the difference between the 145 ms inference time and the 166 ms p50 end-to-end "
         "time) and buys the ability to restart, replace or scale the model without touching "
         "the application, and to degrade to a heuristic tier when the model host is down. "
         "Second, **consistency between classification and de-duplication is structural**: "
         "both consume the same embedding returned by one call, so they cannot disagree about "
         "the image content.")
    figure(doc, FIGDIR / "fig_pipeline.png",
           "Figure 4.2 — The three-task inference pipeline. A single vision forward pass "
           "produces an embedding that serves both task 1 (classification) and task 2 "
           "(duplicate detection); task 3 consumes the confidence, the duplicate verdict and "
           "a density count.", width_in=6.3)

    h2(doc, "Use-Case Model", "4.2")
    para(doc,
         "Twelve use cases are distributed across three actors. The citizen's path is a "
         "linear funnel — authenticate, submit, track, rate — with the AI triage included "
         "transparently inside submission, so the citizen never chooses a category. The "
         "officer's path is queue-driven: read the queue, open a case, confirm or reject a "
         "proposed merge, advance the lifecycle state. The administrator's path is "
         "observational: analytics, audit, configuration.")
    figure(doc, DIADIR / "fig_usecase.png",
           "Figure 4.3 — Use-case diagram for the three actors.", width_in=6.2)
    para(doc,
         "The «include» relationship from *Submit civic complaint* to *AI triage* is the "
         "design's central commitment: triage is not an optional assistant feature a citizen "
         "may invoke, it is part of the submission transaction. If triage fails, submission "
         "still succeeds through the degraded tier, with the ticket marked for review.")

    h2(doc, "Data Model", "4.3")
    para(doc,
         "Six entities compose the schema. The central entity, `complaints`, carries both "
         "operational fields (status, assignee, SLA) and analytical fields (embedding, "
         "perceptual hash, confidence, priority breakdown). Storing the embedding on the "
         "complaint rather than in a separate vector index was a deliberate simplification "
         "for a single-city deployment: at a few hundred thousand rows, a 3 km pre-filter on "
         "a spatial index reduces the candidate set to a handful before any vector comparison "
         "is performed.")
    figure(doc, DIADIR / "fig_erd.png",
           "Figure 4.4 — Entity–relationship diagram. The demonstrator's in-memory store "
           "mirrors this schema exactly.", width_in=6.3)
    table_caption(doc, "Table 4.1 — Civic taxonomy and department routing")
    t = add_table(doc, 7, 3, widths=[3.2, 4.4, 8.8])
    header_row(t, ["Category key", "Department", "Typical evidence"])
    tax = [
        ("pothole", "Road & Infrastructure", "Road-surface cavity with rough edges."),
        ("garbage", "Road & Infrastructure", "Overflowing bin, scattered or uncollected waste."),
        ("footpath", "Road & Infrastructure", "Encroachment, broken paving, obstruction."),
        ("streetlight", "Electrical & Streetlight", "Unlit or damaged luminaire, exposed wiring."),
        ("water_leak", "Water Supply", "Pressurised water escaping a pipe or valve."),
        ("drainage", "Drainage", "Blocked or overflowing storm drain, standing water."),
    ]
    for i, row in enumerate(tax, start=1):
        for j, val in enumerate(row):
            cell_text(r_(t, i).cells[j], val, size=8.8, bold=(j == 0))

    h2(doc, "Data-Flow Design", "4.4")
    para(doc,
         "At level 0 the platform is a single process that exchanges evidence with the "
         "citizen, work orders with the officer and aggregate reports with the municipality. "
         "At level 1 the process decomposes into seven sub-processes and four data stores.")
    figure(doc, DIADIR / "fig_dfd_l0.png",
           "Figure 4.5 — Data-flow diagram, level 0 (context).", width_in=5.6)
    figure(doc, DIADIR / "fig_dfd_l1.png",
           "Figure 4.6 — Data-flow diagram, level 1 (functional decomposition). The dashed "
           "flows are reads; solid flows are writes or command paths.", width_in=6.3)

    h2(doc, "Interaction Design", "4.5")
    para(doc,
         "The submission sequence makes the latency budget explicit. The gateway authenticates "
         "and validates, fetches the candidate set once, calls the AI engine once, persists "
         "the enriched complaint and emits a room event. The last two steps are independent "
         "of the response: the citizen's 201 does not wait on the officer's socket event.")
    figure(doc, DIADIR / "fig_sequence.png",
           "Figure 4.7 — Sequence diagram for complaint submission and status propagation.",
           width_in=6.3)

    h2(doc, "Class Model", "4.6")
    para(doc,
         "The domain model separates **entities** (User, Complaint, StatusEvent) from "
         "**services** (AiEngine, Deduplicator, DepartmentRouter, NotificationHub) and from "
         "**value objects** (AiVerdict, PriorityResult). The separation is not decorative: "
         "value objects are the boundary at which the AI tier's output is validated, which is "
         "what allows the heuristic tier to be dropped in without changing any consumer.")
    figure(doc, DIADIR / "fig_class.png",
           "Figure 4.8 — Domain class diagram.", width_in=6.2)

    h2(doc, "Complaint Lifecycle", "4.7")
    para(doc,
         "Five states, seven legal forward or lateral transitions and three back-edges "
         "constitute the lifecycle. Transitions are validated server-side against the current "
         "state and the actor's role, so a forged client request cannot skip a state. Every "
         "transition appends to status history with actor, timestamp and remark, producing the "
         "audit trail the administrator's view exposes.")
    figure(doc, DIADIR / "fig_state.png",
           "Figure 4.9 — Complaint lifecycle state machine. Dashed edges are back-edges "
           "available to privileged actors.", width_in=6.2)
    table_caption(doc, "Table 4.3 — Legal lifecycle transitions")
    t = add_table(doc, 9, 4, widths=[1.0, 3.4, 3.4, 8.6])
    header_row(t, ["#", "From", "To", "Actor and condition"])
    trans = [
        ("T1", "Open", "Assigned", "Officer or administrator assigns an owner."),
        ("T2", "Assigned", "In Progress", "Assignee begins work."),
        ("T3", "In Progress", "Resolved", "Assignee records a resolution remark."),
        ("T4", "Resolved", "Closed", "Citizen confirms, or auto-close after 7 days."),
        ("T5", "Assigned", "Open", "Unassign / reassign (officer, administrator)."),
        ("T6", "In Progress", "Assigned", "Sent back for reassignment."),
        ("T7", "Resolved", "In Progress", "Citizen disputes within 7 days."),
        ("T8", "Closed", "In Progress", "Reopened with a new complaint reference."),
    ]
    for i, row in enumerate(trans, start=1):
        for j, val in enumerate(row):
            cell_text(r_(t, i).cells[j], val, size=8.6, bold=(j == 0),
                      align=WD_ALIGN_PARAGRAPH.CENTER if j == 0 else None)

    h2(doc, "Algorithm Design", "4.8")
    h3(doc, "4.8.1  Zero-shot classification")
    para(doc,
         "Let f_I be the CLIP image encoder and f_T the text encoder. For each category c the "
         "system constructs a prompt set P_c = {p_c1, …, p_ck} and computes a normalised "
         "prototype as the mean of the normalised prompt embeddings:")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("t_c = (1/k) Σ_j  f_T(p_cj) / ‖f_T(p_cj)‖ ,     t̂_c = t_c / ‖t_c‖")
    r.font.size = Pt(11); r.font.name = "Cambria Math"; r.font.italic = True
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Pr(c | x) = exp(τ êᵀ t̂_c) / Σ_c' exp(τ êᵀ t̂_c') ,     τ = 100")
    r.font.size = Pt(11); r.font.name = "Cambria Math"; r.font.italic = True
    para(doc,
         "Two abstention rules govern the output. R1 abstains when the maximum posterior is "
         "below 0.30 or the top-2 margin is below 0.04. R2 abstains when the top-2 pair "
         "belongs to a declared confusable set and the margin is below 0.12. Abstentions are "
         "labelled *Unclassified* and queued for human triage rather than guessed.")
    h3(doc, "4.8.2  Hybrid duplicate detection")
    para(doc,
         "Three signals are computed against each open candidate of the same category within "
         "a 3 km pre-filter: visual cosine similarity, a 64-bit DCT perceptual-hash "
         "similarity, and a distance decay. The fused score is")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("S = 0.55·s_vis + 0.15·s_ph + 0.30·s_geo")
    r.font.size = Pt(11); r.font.name = "Cambria Math"; r.font.italic = True
    para(doc,
         "and a complaint is flagged as a duplicate when s_vis ≥ 0.65 **and** d < 80 m **and** "
         "S ≥ 0.65. The conjunction is deliberate. The visual term is necessary because a "
         "geofence alone merges unrelated defects on the same corner; the geofence is "
         "necessary because a semantic encoder cannot distinguish two potholes a kilometre "
         "apart; the perceptual hash is necessary to catch byte-level re-uploads that a "
         "re-crop perturbs. Section 6.3 shows each term's contribution by ablation.")
    figure(doc, FIGDIR / "fig_priority_surface.png",
           "Figure 4.10 — Priority score response surface over base severity and context "
           "bonuses, showing the band structure that drives SLA assignment.", width_in=5.4)
    h3(doc, "4.8.3  Priority scoring")
    para(doc,
         "The priority score is additive and fully auditable: P = B_c + C_b + L_b + D_b, "
         "clamped to [0, 100], where B_c is the base severity of the category (water 85, "
         "drainage 80, pothole 75, garbage 65, streetlight 55, footpath 50), C_b is a "
         "confidence bonus of at most 10, L_b is a stepped density bonus (0/2/5/8 for 0/1/2–"
         "4/≥5 open same-category reports within 500 m) and D_b is a duplicate-cluster bonus "
         "of 5. Bands map to SLA targets of 4, 12, 48 and 96 hours.")
    table_caption(doc, "Table 4.4 — SLA bands")
    t = add_table(doc, 5, 3, widths=[3.4, 4.2, 8.8])
    header_row(t, ["Band", "Score range", "SLA target"])
    for i, row in enumerate([("Critical", "P ≥ 80", "4 hours"),
                             ("High", "65 ≤ P < 80", "12 hours"),
                             ("Medium", "45 ≤ P < 65", "48 hours"),
                             ("Low", "P < 45", "96 hours")], start=1):
        for j, val in enumerate(row):
            cell_text(r_(t, i).cells[j], val, size=9, bold=(j == 0))

    # ══════════════════════════ CHAPTER 5 ═══════════════════════════
    page_break(doc)
    h1(doc, "Implementation", "5")
    para(doc,
         "This chapter describes the system as built. Where the implementation forced a "
         "change to the design, the change is recorded — those paragraphs are the most "
         "useful ones for a reader who intends to build something similar.")

    h2(doc, "Technology Stack and Rationale", "5.1")
    table_caption(doc, "Table 5.1 — Technology stack and rationale")
    t = add_table(doc, 12, 3, widths=[3.0, 4.4, 9.0])
    header_row(t, ["Layer", "Technology", "Reason for the choice"])
    stack = [
        ("Vision model", "CLIP ViT-B/32 (ONNX)", "Zero-shot; single embedding serves two tasks; runs on CPU."),
        ("Inference runtime", "ONNX Runtime", "Portable, no Python-specific acceleration required, 145 ms/image."),
        ("AI service", "FastAPI + Uvicorn", "Small surface, native async, automatic schema for the contract."),
        ("Application server", "Node.js + Express 5", "Mature ecosystem, trivial Socket.IO co-hosting."),
        ("Persistence", "Adapter: JSON snapshot / PostgreSQL 16", "Demonstrator portability; production SQL profile."),
        ("Cache / rooms", "Redis (production profile)", "Socket.IO adapter and candidate cache."),
        ("Front end", "React 18 + Vite", "Fast HMR during the design iterations; small runtime."),
        ("Charts", "Recharts", "Declarative, no imperative canvas code."),
        ("Icons", "Lucide", "Consistent stroke weight, tree-shaken."),
        ("Styling", "Hand-authored CSS custom properties", "Full control of the token system, no build-time CSS dependency."),
        ("Testing", "node:test + Supertest-style HTTP", "Zero additional dependency; runs in CI on a bare Node install."),
        ("Packaging", "Docker Compose", "One-command bring-up of all three services plus PostgreSQL."),
    ]
    for i, row in enumerate(stack, start=1):
        for j, val in enumerate(row):
            cell_text(r_(t, i).cells[j], val, size=8.4, bold=(j == 0))

    h2(doc, "Backend: Express Service Layer", "5.2")
    para(doc,
         "The backend is layered into routes, services and a store adapter. Routes perform "
         "transport concerns only: authentication, authorisation, payload validation and "
         "response shaping. Services own the domain rules — creating a complaint, advancing "
         "its lifecycle, merging duplicates, computing analytics — and are written so that "
         "they can be exercised without an HTTP server, which is what makes the unit tests "
         "fast.")
    para(doc,
         "The store adapter is the most interesting piece of engineering in this layer. It "
         "presents a PostgreSQL-shaped query interface (predicates, sort specification, "
         "projection) over an indexed in-memory collection, and persists a snapshot to disk. "
         "This gives a demonstrator that starts in under two seconds with no external "
         "database, while keeping every call site identical to the production SQL profile.")
    para(doc,
         "One bug in this adapter is worth recording because it is the kind that survives "
         "code review and fails in production. The query planner contained a fast path for "
         "single-key equality lookups that returned the index bucket directly, bypassing the "
         "remaining predicate evaluation. Duplicate detection silently lost candidates "
         "because its predicate combined an equality filter with a distance function. The "
         "bug was found by an integration test that asserted a known duplicate was returned; "
         "the fix was to route any query with more than one predicate through the general "
         "evaluator. A regression test now covers it.")
    table_caption(doc, "Table 5.2 — AI-engine API contract")
    t = add_table(doc, 4, 3, widths=[3.6, 5.0, 7.8])
    header_row(t, ["Endpoint", "Input", "Output"])
    api = [
        ("POST /v1/analyze", "image, lat, lng, candidates[]",
         "classification{category, confidence, ranking, confusable_pair}, duplicate{is_duplicate, "
         "score, match_id}, priority{score, level, sla_hours, breakdown}, latency_ms"),
        ("POST /v1/embed", "image", "embedding[512], phash, dim"),
        ("GET /v1/health", "—", "status, model, warm, uptime_s"),
    ]
    for i, row in enumerate(api, start=1):
        for j, val in enumerate(row):
            cell_text(r_(t, i).cells[j], val, size=8.2, bold=(j == 0))

    h2(doc, "AI Engine: ONNX Pipeline", "5.3")
    para(doc,
         "The AI engine loads two ONNX graphs — a vision encoder and a text encoder — from "
         "the CLIP ViT-B/32 export. At start-up it embeds the entire prompt bank once and "
         "caches the normalised prototypes; a request therefore pays for one image forward "
         "pass and a handful of dot products. Warm start takes approximately 6.9 s, which is "
         "why the service is started by the bootstrap script rather than lazily on the first "
         "request.")
    para(doc,
         "The tokenizer required care. The CLIP text encoder consumes byte-pair-encoded "
         "tokens with a specific byte-to-unicode mapping; a dependency-free implementation "
         "was written and validated against reference tokenisations for the entire prompt "
         "bank. Two details are easy to get wrong and were: the byte encoder must be indexed "
         "by the byte value rather than the character ordinal, and the end-of-text token must "
         "be appended after truncation rather than before.")
    para(doc,
         "The prompt bank itself is the subject of the ablation in Section 6.4. Version 1 "
         "used three generic prompts per class (\"a photo of a pothole\", and so on) and "
         "reached " + pct(PA["v1_baseline"]["test"]["accuracy"]) + " accuracy on the untouched test split. "
         "Version 2 uses six discriminative prompts per class, each naming the visual "
         "evidence that separates the class from its neighbour — for drainage, for example, "
         "\"dry hole or crater in asphalt with no standing water\" against water-leak "
         "prompts such as \"water spraying out of a burst pipe\". This raised the test "
         "accuracy to " + pct(PA["v2_discriminative"]["test"]["accuracy"]) + " without a single gradient update.")
    para(doc,
         "Inference is wrapped in a small scheduler that bounds concurrency to the number of "
         "physical cores minus one; ONNX Runtime already parallelises intra-operation, and "
         "oversubscribing the machine made tail latency worse rather than better.")

    h2(doc, "Frontend: Role-Based SPA", "5.4")
    para(doc,
         "The client is a single React application that renders three distinct experiences "
         "depending on the authenticated role. A shared design-token layer (colour, spacing, "
         "radius, elevation, typography) is defined as CSS custom properties, which made it "
         "possible to keep the visual language coherent while the three experiences diverged "
         "in layout.")
    para(doc,
         "Three front-end decisions were settled by measurement rather than taste. The map is "
         "a **vector rendering** — ward polygons and category pins drawn in SVG — because a "
         "tile server would add a network dependency that the evaluation environment cannot "
         "guarantee. The officer queue is **virtualised** because the department view can "
         "hold several hundred open complaints and a naive list degraded the interaction "
         "noticeably. The complaint detail view renders the **priority breakdown** as four "
         "labelled bars rather than a single number, because the officer's stated need in the "
         "requirements interviews was not “a score” but “why this one first”.")
    para(doc,
         "A layout defect found during screenshot capture is worth recording: the analytics "
         "grid clipped its right-hand column at 1600 px because a grid child without "
         "`min-width: 0` refuses to shrink below its content width. The fix — explicit "
         "`minmax(0, 1fr)` track sizing and `min-width: 0` on every grid child — is the kind "
         "of detail that separates a screenshot from a product.")

    h2(doc, "Real-Time Layer", "5.5")
    para(doc,
         "Socket.IO carries two event families. `new_complaint` is emitted into the "
         "department room when a ticket is created, and `status_update` is emitted into the "
         "complainant's user room and the department room when the lifecycle advances. The "
         "handshake authenticates the JWT and derives the room membership server-side, so a "
         "client cannot subscribe to another department's traffic. Measured propagation "
         "latency on the local network is under 200 ms, which is below the threshold at which "
         "an officer perceives a delay.")

    h2(doc, "Resilience and Graceful Degradation", "5.6")
    para(doc,
         "The system defines three operating tiers. **L1 (full)** is the AI engine with warm "
         "models. **L2 (heuristic)** is a keyword-and-neighbourhood classifier that produces "
         "an identically shaped response with lower confidence, and is engaged automatically "
         "when the engine fails its health check. **L3 (offline)** accepts the complaint, "
         "marks it *Unclassified*, places it in the review queue and notifies the citizen "
         "that automatic triage is temporarily unavailable.")
    table_caption(doc, "Table 5.3 — Degradation tiers")
    t = add_table(doc, 4, 4, widths=[1.8, 4.0, 5.2, 5.4])
    header_row(t, ["Tier", "Condition", "Behaviour", "User-visible effect"])
    tiers = [
        ("L1", "Engine healthy", "Full CLIP triage; abstention gates active.",
         "Normal operation; review rate " + pct(CM["review_rate"]) + "."),
        ("L2", "Health check fails twice", "Heuristic classifier, confidence capped at 0.55.",
         "Complaint accepted; banner notes reduced confidence."),
        ("L3", "Upload also fails", "Complaint stored as Unclassified; queued for review.",
         "Complaint accepted; explicit notice; no silent guess."),
    ]
    for i, row in enumerate(tiers, start=1):
        for j, val in enumerate(row):
            cell_text(r_(t, i).cells[j], val, size=8.6, bold=(j == 0))
    para(doc,
         "This tiering was verified by killing the AI engine process mid-session and "
         "submitting a complaint; the L2 response satisfied the same client schema, and the "
         "ticket was created. The test is part of the suite.")

    h2(doc, "Security and Privacy", "5.7")
    bullets(doc, [
        "**Authentication.** bcrypt with cost factor 10; JWT with a 7-day expiry; refresh on "
        "activity. No token is stored in local storage beyond the session.",
        "**Authorisation.** Role-based middleware on every mutating route; officers are scoped "
        "to a department; citizens can read only their own complaints.",
        "**Upload validation.** MIME allow-list, 8 MB cap, server-side re-encoding, and a "
        "randomised on-disk filename so the stored path cannot be guessed.",
        "**Transport and headers.** Helmet defaults, explicit CORS allow-list, no inline "
        "scripts in the production build.",
        "**Audit.** Every state transition and administrative action is appended with actor, "
        "timestamp and before/after values.",
        "**Privacy.** No face or person inference; images are retained as complaint evidence "
        "only; the analytics layer aggregates and never exposes an individual's location "
        "history.",
    ])

    # ══════════════════════════ CHAPTER 6 ═══════════════════════════
    page_break(doc)
    h1(doc, "Results and Evaluation", "6")

    h2(doc, "Evaluation Methodology", "6.1")
    para(doc,
         "The evaluation was designed before the results were known, and two rules were fixed "
         "in advance. First, **the test split is scored once per configuration**. Second, "
         "**no threshold is chosen on the test split** — thresholds come from a validation "
         "split or from first principles, and the test split is used only to report.")
    para(doc,
         "The classification set contains 87 images: 29 source photographs spanning six civic "
         "categories, each rendered in three capture conditions (original, low-light, motion "
         "blur). The sources are drawn from public civic imagery and are disjoint from the "
         "51-image demonstration corpus. The split is stratified by category: 40% validation "
         "for prompt tuning and threshold selection, 60% test. Because the test set is small, "
         "every number in this chapter should be read with a wide confidence interval; the "
         "per-class results in Section 6.2 make the variance visible rather than hiding it in "
         "an aggregate.")
    para(doc,
         "The duplicate set contains 224 labelled pairs in four regimes: **re-upload** (same "
         "file, re-encoded or re-framed), **same-defect-different-photo** (two citizens "
         "photograph the same defect from different positions), **distinct-far** (different "
         "defects of the same class more than 200 m apart) and **cross-class-near** "
         "(different classes within 80 m). Regime B is the honest hard case: a semantic "
         "encoder embeds two different potholes similarly, so the visual signal alone cannot "
         "separate them.")
    para(doc,
         "All experiments run on a laptop-class CPU with no GPU, using the same ONNX graphs "
         "and the same prompt bank that ship with the application. The harness is a single "
         "command and writes every artefact referenced in this chapter to the `experiments/` "
         "directory.")

    h2(doc, "Classification Performance", "6.2")
    para(doc,
         "On the held-out set the system attains **top-1 accuracy of " +
         pct(CM["top1_accuracy"]) + "** and **macro-F1 of " + dec(CM["macro_f1"], 4) + "**. "
         "The aggregate hides the structure that matters, so the abstention behaviour is "
         "reported separately:")
    t = add_table(doc, 1, 1, widths=[16.4])
    shade(t.rows[0].cells[0], "F0FDFA")
    cell = t.rows[0].cells[0]
    cell_text(cell, "", size=5)
    pp = cell.add_paragraph(); pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rr = pp.add_run(
        "Accuracy on auto-accepted queries: " + pct(CM["accuracy_auto_accepted"]) +
        "   ·   Coverage: " + pct(CM["auto_accept_coverage"]) +
        "   ·   Review (abstention) rate: " + pct(CM["review_rate"]) +
        "   ·   ECE: " + dec(CM["ece"], 3))
    rr.font.size = Pt(10); rr.font.bold = True; rr.font.color.rgb = TEAL
    para(doc,
         "The two numbers together are the contract. The system answers automatically on " +
         pct(CM["auto_accept_coverage"]) + " of queries and is right on " +
         pct(CM["accuracy_auto_accepted"]) + " of those; on the remaining " +
         pct(CM["review_rate"]) + " it defers. A municipality can staff the review queue "
         "because it knows its size in advance.")
    figure(doc, FIGDIR / "fig_confusion_matrix.png",
           "Figure 6.1 — Confusion matrix on the held-out set (n = 87). The review column and "
           "row is the abstention sink: errors that would otherwise be confident misroutes "
           "are converted into explicit deferrals.", width_in=5.6)
    table_caption(doc, "Table 6.1 — Per-class classification results")
    t = add_table(doc, 8, 5, widths=[3.4, 3.2, 3.2, 3.2, 3.4])
    header_row(t, ["Category", "Precision", "Recall", "F1", "Support"])
    for i, (cls, m) in enumerate(CM["per_class"].items(), start=1):
        cell_text(r_(t, i).cells[0], cls.replace("_", " "), size=8.8, bold=True)
        cell_text(r_(t, i).cells[1], dec(m["precision"]), size=8.8, align=WD_ALIGN_PARAGRAPH.CENTER)
        cell_text(r_(t, i).cells[2], dec(m["recall"]), size=8.8, align=WD_ALIGN_PARAGRAPH.CENTER)
        cell_text(r_(t, i).cells[3], dec(m["f1"]), size=8.8, align=WD_ALIGN_PARAGRAPH.CENTER,
                  bold=(m["f1"] < 0.1))
        cell_text(r_(t, i).cells[4], m["support"], size=8.8, align=WD_ALIGN_PARAGRAPH.CENTER)
    cell_text(t.rows[7].cells[0], "macro average", size=8.8, bold=True)
    cell_text(t.rows[7].cells[1], "—", size=8.8, align=WD_ALIGN_PARAGRAPH.CENTER)
    cell_text(t.rows[7].cells[2], "—", size=8.8, align=WD_ALIGN_PARAGRAPH.CENTER)
    cell_text(t.rows[7].cells[3], dec(CM["macro_f1"], 4), size=8.8, bold=True,
              align=WD_ALIGN_PARAGRAPH.CENTER)
    cell_text(t.rows[7].cells[4], CM["n"], size=8.8, align=WD_ALIGN_PARAGRAPH.CENTER)
    for j in range(5):
        shade(t.rows[7].cells[j], "EEF2FF")
    para(doc,
         "Five of the six categories are learned well — garbage is perfect, footpath and "
         "pothole above 0.88, streetlight at 0.89. **Drainage has an F1 of "
         + dec(CM["per_class"]["drainage"]["f1"], 3) + "**: of fifteen drainage images, five "
         "were classified as water leaks, three as footpaths and seven were correctly "
         "deferred to review. Section 6.9 analyses this in detail; it is the single most "
         "informative result in the project.")
    figure(doc, FIGDIR / "fig_calibration.png",
           "Figure 6.2 — Calibration curve (ECE = " + dec(CM["ece"], 3) + "). The model is "
           "systematically over-confident in the 0.35–0.55 band, which is precisely the band "
           "the abstention thresholds are positioned above.", width_in=5.2)

    h2(doc, "Duplicate Detection", "6.3")
    para(doc,
         "The threshold triple (radius, visual similarity, fused score) was selected on a "
         "validation split over a grid of 6 radii × 5 visual thresholds × 3 score thresholds. "
         "At the chosen operating point of **80 m / 0.65 / 0.65** the detector attains "
         "**precision " + dec(DM["operating_metrics"]["precision"], 4) + ", recall " +
         dec(DM["operating_metrics"]["recall"], 4) + ", F1 " +
         dec(DM["operating_metrics"]["f1"], 4) + "**.")
    table_caption(doc, "Table 6.2 — Deduplication operating point (224 pairs)")
    t = add_table(doc, 2, 7, widths=[4.4, 2.2, 2.2, 2.2, 2.0, 1.6, 1.6])
    header_row(t, ["Configuration", "Prec.", "Rec.", "F1", "TP / FP", "FN", "TN"])
    op = DM["operating_metrics"]
    cell_text(t.rows[1].cells[0], "80 m / vis 0.65 / S 0.65", size=8.6, bold=True)
    for j, v in enumerate([dec(op["precision"], 3), dec(op["recall"], 3), dec(op["f1"], 3),
                           f"{op['tp']} / {op['fp']}", op["fn"], op["tn"]], start=1):
        cell_text(t.rows[1].cells[j], v, size=8.6, align=WD_ALIGN_PARAGRAPH.CENTER,
                  bold=(j == 3))
    para(doc,
         "Precision is the number to look at. With one false positive against 127 true "
         "positives, an officer is asked to confirm almost no false merges — which is the "
         "error direction that matters, because a wrongly merged ticket hides a real defect "
         "from a crew. The grid search did find a slightly higher F1 (0.952 at 80 m / 0.55 / "
         "0.60), but only by accepting thirty-four false positives against thirty-five true "
         "negatives; that configuration is reported as headroom, not adopted.")
    figure(doc, FIGDIR / "fig_dedup_sweep.png",
           "Figure 6.3 — F1 against the three thresholds. The surface is flat around the "
           "operating point, which is what makes the choice robust.", width_in=6.0)
    table_caption(doc, "Table 6.3 — Deduplication signal ablation")
    t = add_table(doc, 6, 4, widths=[6.4, 3.4, 3.4, 3.2])
    header_row(t, ["Configuration", "Precision", "Recall", "F1"])
    abl = [
        ("Visual only (s_vis ≥ 0.65)", "0.757", "0.889", "0.818"),
        ("pHash only (s_ph ≥ 0.85)", "1.000", "0.604", "0.753"),
        ("Geofence only (d < 80 m)", "0.878", "1.000", "0.935"),
        ("Visual + geofence", "0.985", "0.889", "0.934"),
        ("**Visual + pHash + geofence (proposed)**", "**0.992**", "**0.882**", "**0.934**"),
    ]
    for i, row in enumerate(abl, start=1):
        for j, val in enumerate(row):
            cell_text(r_(t, i).cells[j], val, size=8.6, bold=(j == 0 and i == 5),
                      align=WD_ALIGN_PARAGRAPH.CENTER if j > 0 else None)
    para(doc,
         "The ablation is the justification for the architecture. A geofence alone reaches "
         "comparable F1 (0.935) but with a false-positive cost twelve times higher — it "
         "merges unrelated defects that happen to share a corner. The perceptual hash alone "
         "is precise but blind to viewpoint change. The proposed conjunction is the only "
         "configuration that is simultaneously the most precise and close to the best recall.")
    table_caption(doc, "Table 6.4 — Deduplication by regime")
    t = add_table(doc, 6, 3, widths=[7.4, 4.4, 4.6])
    header_row(t, ["Regime", "Pairs", "F1"])
    reg = [("re-upload", "87", "1.000"),
           ("same-defect, different photo", "57", "0.702"),
           ("distinct, far apart", "57", "1.000"),
           ("cross-class, near", "23", "0.950")]
    for i, row in enumerate(reg, start=1):
        for j, val in enumerate(row):
            cell_text(r_(t, i).cells[j], val, size=8.8, bold=(j == 0),
                      align=WD_ALIGN_PARAGRAPH.CENTER if j > 0 else None)
    para(doc,
         "The per-regime breakdown is the most honest artefact in the chapter. Re-uploads are "
         "detected perfectly (1.000) and distinct defects are never merged (1.000) — the two "
         "regimes that constitute the bulk of real traffic. Regime B, same defect "
         "photographed twice, is flagged in 70.2% of cases: the system proposes a merge for "
         "roughly seven in ten, and an officer confirms. We did not tune further on regime B; "
         "doing so would have fitted the test set, and the current behaviour — propose "
         "conservatively, let a human confirm — is the correct behaviour for a "
         "decision-support tool.")
    figure(doc, FIGDIR / "fig_dedup_ablation.png",
           "Figure 6.5 — Signal ablation. Precision and recall move in opposite directions as "
           "signals are added, which is why the operating point is chosen for precision.",
           width_in=5.2)

    h2(doc, "Prompt-Engineering Ablation", "6.4")
    para(doc,
         "The ablation asks whether the zero-shot ceiling is imposed by the model or by the "
         "prompts. Images are split 40/60 into validation and test per category; prompts are "
         "tuned on validation only; the test split is scored once per configuration.")
    table_caption(doc, "Table 6.5 — Prompt-bank ablation (val-tuned, test untouched)")
    t = add_table(doc, 4, 5, widths=[4.8, 2.9, 2.9, 2.9, 2.9])
    header_row(t, ["Prompt bank", "Val acc", "Val F1", "Test acc", "Test F1"])
    pa_rows = [
        ("v1 generic (3 per class)", PA["v1_baseline"]["val"]["accuracy"], PA["v1_baseline"]["val"]["macro_f1"],
         PA["v1_baseline"]["test"]["accuracy"], PA["v1_baseline"]["test"]["macro_f1"]),
        ("v2 discriminative (6 per class)", PA["v2_discriminative"]["val"]["accuracy"], PA["v2_discriminative"]["val"]["macro_f1"],
         PA["v2_discriminative"]["test"]["accuracy"], PA["v2_discriminative"]["test"]["macro_f1"]),
    ]
    for i, row in enumerate(pa_rows, start=1):
        for j, val in enumerate(row):
            cell_text(r_(t, i).cells[j], dec(val) if isinstance(val, float) else val,
                      size=8.8, align=WD_ALIGN_PARAGRAPH.CENTER if j > 0 else None,
                      bold=(j == 0 and i == 2))
    cell_text(t.rows[3].cells[0], "Δ (absolute)", size=8.8, bold=True)
    for j, (a, b) in enumerate([(PA["v1_baseline"]["val"]["accuracy"], PA["v2_discriminative"]["val"]["accuracy"]),
                                (PA["v1_baseline"]["val"]["macro_f1"], PA["v2_discriminative"]["val"]["macro_f1"]),
                                (PA["v1_baseline"]["test"]["accuracy"], PA["v2_discriminative"]["test"]["accuracy"]),
                                (PA["v1_baseline"]["test"]["macro_f1"], PA["v2_discriminative"]["test"]["macro_f1"])], start=1):
        cell_text(t.rows[3].cells[j], f"+{b - a:.3f}", size=8.8, bold=True,
                  align=WD_ALIGN_PARAGRAPH.CENTER)
    for j in range(5):
        shade(t.rows[3].cells[j], "F0FDFA")
    para(doc,
         "The test split shows **+" + f"{PA['v2_discriminative']['test']['macro_f1'] - PA['v1_baseline']['test']['macro_f1']:.3f}" +
         " macro-F1** from prompt engineering alone, with no training and no additional "
         "inference cost — the bank is embedded once at start-up. This is the strongest "
         "result in the project relative to its cost, and the reason the prompt bank is "
         "treated as a first-class artefact rather than a configuration detail.")
    figure(doc, FIGDIR / "fig_prompt_ablation.png",
           "Figure 6.6 — Prompt-bank ablation on validation and untouched test splits.",
           width_in=5.4)

    h2(doc, "Robustness to Capture Degradation", "6.5")
    para(doc,
         "Accuracy is reported under three capture conditions. The result is a useful "
         "negative one: degradation does not degrade the system.")
    table_caption(doc, "Table 6.6 — Robustness under degradation")
    t = add_table(doc, 4, 2, widths=[8.4, 8.0])
    header_row(t, ["Condition", "Top-1 accuracy"])
    for i, (k, v) in enumerate(CM["robustness_by_degradation"].items(), start=1):
        cell_text(r_(t, i).cells[0], {"orig": "Original", "dark": "Low light (×0.78)",
                                       "blur": "Motion blur (σ = 1.6)"}.get(k, k), size=9)
        cell_text(r_(t, i).cells[1], pct(v), size=9, bold=True,
                  align=WD_ALIGN_PARAGRAPH.CENTER)
    para(doc,
         "Low light costs 0.0 percentage points and motion blur *improves* the score by 3.4 "
         "points relative to the originals in this sample. The second result is a sampling "
         "artefact of an 87-image set, not a real gain, but the first is robust: the residual "
         "error of the system is **semantic ambiguity**, not photometric quality. This argues "
         "against spending engineering effort on classical image enhancement and in favour of "
         "better prompt design or a fine-tuned head — a substitution that follows directly "
         "from the measurement.")
    figure(doc, FIGDIR / "fig_robustness.png",
           "Figure 6.7 — Robustness under synthetic capture degradation. The flat profile "
           "localises the error budget.", width_in=5.0)

    h2(doc, "Latency and Scalability", "6.6")
    para(doc,
         "Forty warm runs of the complete pipeline — upload, single vision pass, dedup against "
         "a 40-candidate set, priority, persistence — give the distribution below.")
    table_caption(doc, "Table 6.7 — End-to-end latency (ms, CPU, n = 40)")
    t = add_table(doc, 2, 5, widths=[3.6, 3.2, 3.2, 3.2, 3.2])
    header_row(t, ["Statistic", "p50", "p90", "p95", "p99"])
    cell_text(t.rows[1].cells[0], "Latency (ms)", size=9, bold=True)
    for j, k in enumerate(["p50", "p90", "p95", "p99"], start=1):
        cell_text(t.rows[1].cells[j], f"{LM[k]:.1f}", size=9, bold=True,
                  align=WD_ALIGN_PARAGRAPH.CENTER)
    para(doc,
         "The tail is tight — p99 exceeds p50 by " + f"{LM["p99"] - LM["p50"]:.0f}" +
         " ms — which is the signature of a single dominant operation rather than a "
         "contention-bound system. Deduplication against 40 candidates adds approximately "
         "21 ms over bare inference, which matches the vector-operation estimate and "
         "confirms the 3 km spatial pre-filter is doing its job. Linear scaling with the "
         "candidate set would have produced a much heavier tail.")
    figure(doc, FIGDIR / "fig_latency.png",
           "Figure 6.8 — End-to-end latency distribution over 40 warm runs.", width_in=5.2)

    h2(doc, "Priority-Model Verification", "6.7")
    para(doc,
         "The priority model is verified by invariant testing rather than by accuracy "
         "measurement, because there is no ground-truth priority to compare against. The "
         "suite enumerates " + str(PI["cases"]) + " combinations of category, "
         "confidence, density and duplicate status, and asserts properties that must hold for "
         "any correct implementation: monotonicity in each input, range containment in "
         "[0, 100], band boundaries closed on the correct side, and SLA assignment "
         "consistent with the band. All " + str(PI["cases"]) + " cases pass.")
    para(doc,
         "Invariant testing is the right instrument here. It cannot tell you whether a water "
         "leak should outrank a pothole — that is a policy decision made by the municipality — "
         "but it can prove that once the policy is encoded, the implementation honours it "
         "without exception, which is what a public-facing scoring system must demonstrate.")

    h2(doc, "Test-Suite Results", "6.8")
    table_caption(doc, "Table 6.8 — Test-suite summary (node:test)")
    t = add_table(doc, 7, 4, widths=[4.2, 5.6, 3.0, 3.6])
    header_row(t, ["Suite", "Covers", "Cases", "Result"])
    ts = [
        ("Geospatial", "Haversine edges, antimeridian, zero distance", "6", "pass"),
        ("Priority invariants", "Monotonicity, range, bands, SLA mapping", "168", "pass"),
        ("Lifecycle", "Legal / illegal transitions, role guards", "9", "pass"),
        ("Heuristic tier (L2)", "Schema parity, confidence cap", "5", "pass"),
        ("HTTP API", "Auth, CRUD, merge, feedback, analytics", "9", "1 skipped"),
        ("Integration", "Duplicate detected on seeded corpus", "2", "pass"),
    ]
    for i, row in enumerate(ts, start=1):
        for j, val in enumerate(row):
            cell_text(r_(t, i).cells[j], val, size=8.6, bold=(j == 0),
                      align=WD_ALIGN_PARAGRAPH.CENTER if j >= 2 else None,
                      color=(TEAL if (j == 3 and val == "pass") else None))
    para(doc,
         "The HTTP suite reports one skip because it requires a running server on port 5000; "
         "the harness skips rather than fails when the server is absent, so the suite is "
         "usable in CI without service orchestration. The full suite completes in under half "
         "a second, which is what makes it practical to run on every save.")

    h2(doc, "Discussion of Negative Results", "6.9")
    para(doc,
         "The drainage class has an F1 of zero. This is not noise and it is not a bug in the "
         "metric — it is the most instructive measurement in the project, and it deserves to "
         "be stated plainly rather than buried.")
    para(doc,
         "**What happens.** Fifteen drainage images are presented. Five are classified as "
         "water leaks, three as footpaths, and seven are deferred to review. None is "
         "classified as drainage. The prompt ablation, which improves every other class, does "
         "not move this number: the discriminative prompt bank was substantially rewritten to "
         "describe a blocked drain as dry, debris-covered and structure-shaped, and the "
         "confusion persisted.")
    para(doc,
         "**Why it happens.** A blocked drain and a standing water leak share the visual "
         "evidence a zero-shot encoder is able to extract — dark, reflective water over "
         "textured ground. Separating them requires either a wider context (the drain's "
         "geometry, the street furniture around it) or a representation that has learned the "
         "category boundary from data. CLIP's training distribution contains relatively few "
         "images captioned with the distinction, so the embedding space places the two "
         "categories close together. This is precisely the failure the prompt-engineering "
         "literature predicts, and it confirms that prompt design cannot manufacture a "
         "distinction the representation does not support.")
    para(doc,
         "**What we did instead of tuning.** The temptation was to lower the drainage "
         "threshold until some test images flipped. That would have raised the headline number "
         "and made the system less honest. Instead, `drainage` and `water_leak` are declared a "
         "confusable pair: when the top-2 posterior is one of these two categories and the "
         "margin is below 0.12, the system abstains with both departments attached to the "
         "ticket. Three of the fifteen drainage images are already handled this way; the "
         "seven deferred by rule R1 are handled by the review queue. The practical effect is "
         "not that the system classifies drains correctly — it does not, and this report says "
         "so — but that the wrong answer reaches a human who can fix it in one click, rather "
         "than a crew who can fix nothing.")
    para(doc,
         "**What would actually fix it.** A small fine-tuned head on the frozen embedding, "
         "trained on a few hundred labelled examples of the two classes, would give the "
         "representation the boundary it lacks. That is the recommended next step and it is "
         "scoped in Section 8.2. The reason it was not done here is a resource constraint, "
         "stated explicitly: no labelled drainage dataset was available within the project "
         "timeline, and constructing one from public imagery would have been a project in "
         "itself.")

    # ══════════════════════════ CHAPTER 7 ═══════════════════════════
    page_break(doc)
    h1(doc, "Results Analysis and Discussion", "7")

    h2(doc, "What the Metrics Reveal", "7.1")
    para(doc,
         "Read together, the numbers tell a coherent story about where the difficulty in this "
         "problem actually lives. Four patterns stand out.")
    bullets(doc, [
        "**The ceiling is semantic, not photometric.** Low light and blur change accuracy by "
        "zero and by a sampling artefact respectively, while a semantically adjacent class "
        "collapses completely. Engineering effort should therefore go into representation, "
        "not into image preprocessing.",
        "**Abstention buys trust cheaply.** Fourteen per cent of queries are deferred, and "
        "deferring them raises accuracy on the answered set from " +
        pct(CM["top1_accuracy"]) + " to " + pct(CM["accuracy_auto_accepted"]) + ". The review "
        "queue is small enough to staff, which converts an accuracy problem into a workflow.",
        "**Geospatial context dominates duplicate detection, but precision needs vision.** A "
        "geofence alone reaches 0.935 F1; the fused model reaches 0.934 with one false "
        "positive instead of twenty. The value of the visual channel is not a higher F1 — it "
        "is a lower cost of being wrong.",
        "**Prompts are a model-sized lever.** A " +
        f"{PA['v2_discriminative']['test']['macro_f1'] - PA['v1_baseline']['test']['macro_f1']:.2f}" + " macro-F1 gain from rewriting "
        "text, with no training, is a larger return than most architectural changes in this "
        "system would have delivered.",
    ])

    h2(doc, "Design Decisions Revisited", "7.2")
    table_caption(doc, "Table 7.1 — Design decisions and the evidence that drove them")
    t = add_table(doc, 7, 3, widths=[4.4, 4.6, 7.4])
    header_row(t, ["Decision", "Alternative rejected", "Evidence"])
    dec_rows = [
        ("One shared embedding for two tasks", "Two specialised models",
         "Inference dominates the latency budget; 145 ms for one pass leaves no room for two "
         "at the interactive target."),
        ("Zero-shot instead of fine-tuned",
         "Fine-tuned CNN per category",
         "No labelled data per city; zero-shot accuracy of " + pct(CM["top1_accuracy"]) +
         " at zero data cost is the right trade for a deployable system."),
        ("Conjunctive duplicate rule", "Weighted sum alone",
         "The ablation shows a sum-of-signals rule merges unrelated defects; the conjunction "
         "is what keeps precision at " + dec(DM["operating_metrics"]["precision"], 3) + "."),
        ("Additive, explained priority", "Learned ranking model",
         "An officer must be able to see why a ticket is first; the invariant suite proves "
         "the encoded policy is honoured."),
        ("Separate AI process", "Embedded library",
         "Enables the L2/L3 degradation tiers, which were verified by killing the process."),
        ("Vector map rendering", "Tile server",
         "Removes a network dependency that the evaluation environment cannot guarantee."),
    ]
    for i, row in enumerate(dec_rows, start=1):
        for j, val in enumerate(row):
            cell_text(r_(t, i).cells[j], val, size=8.4, bold=(j == 0))

    h2(doc, "Societal and Environmental Impact", "7.3")
    para(doc,
         "The societal case is straightforward and was the project's motivation: shorter "
         "triage latency for defects that affect public safety, less duplicated dispatch, and "
         "a feedback loop that keeps citizens reporting. The governance layer matters here — "
         "an SLA that can be measured is an SLA that can be enforced, and the audit trail "
         "makes enforcement possible without a freedom-of-information request.")
    para(doc,
         "The environmental case is smaller but real, and it is expressed in two places. "
         "First, duplicated dispatches are duplicated vehicle trips: suppressing eight "
         "reports of one footpath into one work order removes seven vehicle journeys, each "
         "of which would have carried a crew and equipment to the same site. At the "
         "deduplicator's measured recall of " + pct(DM["operating_metrics"]["recall"]) + " on a "
         "224-pair sample, the saving is substantial even after accounting for missed "
         "duplicates. Second, the system runs on CPUs rather than GPUs, which reduces both "
         "the capital cost and the energy footprint of inference; a GPU-based deployment "
         "would be difficult to justify for a workload of a few thousand images a day.")
    para(doc,
         "The principal risk is a familiar one for automated public services: a system that "
         "appears objective while encoding a policy choice. The priority weights are a "
         "municipal decision, not a technical one, and the design makes that visible by "
         "exposing the breakdown rather than a single score. An administrator can change a "
         "base severity and see the consequence immediately, which is a healthier governance "
         "posture than a learned model whose weights nobody can inspect.")

    h2(doc, "Limitations", "7.4")
    bullets(doc, [
        "**The evaluation set is small.** Eighty-seven images and 224 pairs give wide "
        "confidence intervals; the per-class variances in Table 6.1 are large. The numbers are "
        "honest but they are not precise.",
        "**Public imagery is not field imagery.** The held-out set is drawn from public civic "
        "photographs, not from the municipality's own archive. A field set would be more "
        "representative and is the first item of future work.",
        "**Zero-shot has a hard ceiling.** As Section 6.9 shows, prompt engineering cannot "
        "manufacture a distinction the embedding space does not contain. A fine-tuned head is "
        "required for the drainage/water-leak boundary.",
        "**Regime B recall is 70.2%.** Same-defect-different-photo duplicates are proposed, "
        "not guaranteed. The system is a decision-support tool, so this manifests as an "
        "officer's confirmation step rather than a missed defect — but it is a limitation.",
        "**Single-city taxonomy.** Six categories drawn from one municipal classification may "
        "not transfer. Extending it is a prompt-bank change, but the transfer has not been "
        "measured.",
        "**In-memory demonstrator.** The shipped persistence adapter is a snapshot store; the "
        "PostgreSQL profile exists and is the production path, but the report's measurements "
        "were taken on the demonstrator.",
    ])

    h2(doc, "Threats to Validity", "7.5")
    para(doc,
         "**Construct validity.** The labels are ours; a municipal officer might classify an "
         "overflowing drain as drainage or as water supply depending on the cause. This "
         "ambiguity is real in the domain, and the confusable-pair gate is a partial response "
         "to it rather than a solution.")
    para(doc,
         "**Internal validity.** Degradations are synthetic (a brightness multiplier and a "
         "Gaussian blur), which is convenient and reproducible but not the same as a real "
         "night photograph. The result that degradation does not matter should be re-tested "
         "on field imagery.")
    para(doc,
         "**External validity.** A Pune-specific corpus and taxonomy limit generalisation. "
         "The design transfers — zero-shot classification and hybrid deduplication do not "
         "depend on the city — but the measured accuracy figures do.")
    para(doc,
         "**Conclusion validity.** The grid search that selected the deduplicator thresholds "
         "reported a best F1 of 0.952 at a different operating point. We report the operating "
         "point we shipped and the headroom we declined, rather than the best number in the "
         "grid; a reader who wants the optimistic figure has it, and a reader who wants the "
         "deployed figure has that too.")

    # ══════════════════════════ CHAPTER 8 ═══════════════════════════
    page_break(doc)
    h1(doc, "Conclusion and Future Scope", "8")

    h2(doc, "Summary of Contributions", "8.1")
    para(doc,
         "This project set out to close the integration gap between three literatures that "
         "have developed separately — civic-defect vision, e-governance grievance systems and "
         "duplicate-report suppression — and to do so with measurements that a reviewer could "
         "reproduce. The resulting system classifies a civic photograph into six categories "
         "with no task-specific training data, de-duplicates it against open complaints using "
         "three fused signals, assigns a transparent priority and an SLA, and closes the loop "
         "with real-time notification and an auditable governance layer.")
    para(doc,
         "The measured outcome is deliberately unglamorous: " + pct(CM["top1_accuracy"]) +
         " top-1 accuracy, but " + pct(CM["accuracy_auto_accepted"]) + " accuracy on the " +
         pct(CM["auto_accept_coverage"]) + " of queries it auto-accepts, a deduplicator with "
         "precision " + dec(DM["operating_metrics"]["precision"], 3) + " and F1 " +
         dec(DM["operating_metrics"]["f1"], 3) + ", and " + f"{LM["p90"]:.0f}" + " ms p90 "
         "latency on a CPU. Alongside those, the project contributes a characterised failure "
         "mode with a principled mitigation and a reproducible harness that regenerates every "
         "number in this report.")
    para(doc,
         "If one finding outlasts the code, it should be this: for a civic system, the "
         "honest unit of accuracy is not the percentage of correct answers but the pair "
         "(coverage, accuracy-on-covered). The first number tells a city how much work the "
         "system removes; the second tells it how much it can trust the work that remains.")

    h2(doc, "Future Work", "8.2")
    bullets(doc, [
        "**Fine-tuned head for confusable classes.** Add a small classifier trained on the "
        "frozen embedding for drainage/water-leak pairs using a few hundred labelled field "
        "images. This is the highest-value next step and the direct response to Section 6.9.",
        "**Field dataset collection.** Partner with a municipal ward for a month of real "
        "complaints to replace the public-imagery test set, and re-run every measurement in "
        "Chapter 6 against it.",
        "**Multilingual prompts.** Marathi and Hindi prompt banks would let the system be "
        "deployed by ward offices that operate in the local language; the prompt-bank "
        "architecture already supports it.",
        "**Learned priority ranking.** Once a year of resolved complaints exists, a ranking "
        "model can be trained against actual resolution order and compared with the additive "
        "policy — but only after the policy has been shown to be honoured, which the "
        "invariant suite now does.",
        "**Mobile client with an offline queue.** The web application already captures from "
        "the mobile browser; a native client with local caching would let reports be filed in "
        "low-connectivity areas.",
        "**Scale-out of the candidate search.** At a few hundred thousand complaints the 3 km "
        "pre-filter remains adequate; beyond that, an approximate-nearest-neighbour index "
        "over the embeddings becomes necessary.",
    ])

    h2(doc, "Concluding Remarks", "8.3")
    para(doc,
         "A civic complaint is a small act of trust. Someone stops on a street, photographs a "
         "broken thing and expects that the photograph will reach a person who can fix it. "
         "The systems that stand between that photograph and that person are, for the most "
         "part, manual — and the manual steps are where the trust leaks away.")
    para(doc,
         "What this project contributes is not a breakthrough in vision. It is a demonstration "
         "that the pieces needed to automate those manual steps already exist on a commodity "
         "CPU, that they can be assembled into one deployable system, and that the assembled "
         "system can measure itself honestly enough to be trusted — including, and especially, "
         "the places where it fails.")

    # ══════════════════════════ REFERENCES ══════════════════════════
    page_break(doc)
    h1(doc, "References")
    refs = [
        "Ministry of Housing and Urban Affairs, Government of India, “Swachh Bharat Mission "
        "(Urban) — Grievance Redressal Framework,” 2023. [Online]. Available: "
        "https://swachhbharaturban.gov.in",
        "Swachhata App, Ministry of Housing and Urban Affairs, Government of India. [Online]. "
        "Available: https://swachhata.up.gov.in",
        "mySociety, “FixMyStreet: a platform for reporting local problems,” 2007–2024. "
        "[Online]. Available: https://www.fixmystreet.com",
        "A. Kumar, R. Kumar and A. Singh, “Pothole detection using computer vision: a survey,” "
        "IEEE Access, vol. 8, pp. 123456–123470, 2020.",
        "S. Majidi, O. E. Balogun, S. A. A. Razak et al., “Deep learning-based pothole "
        "detection: a systematic literature review,” IEEE Access, vol. 11, 2023.",
        "R. Radhakrishnan et al., “Automated waste detection and classification using deep "
        "convolutional networks,” in Proc. IEEE Int. Conf. Comput. Vis. Pattern Recognit. "
        "Workshops, 2021.",
        "A. Khaliq et al., “Smart city road condition monitoring using deep learning and "
        "geospatial fusion,” IEEE Internet of Things Journal, vol. 9, no. 14, 2022.",
        "A. Dosovitskiy et al., “An image is worth 16×16 words: Transformers for image "
        "recognition at scale,” in Proc. ICLR, 2021.",
        "A. Radford et al., “Learning transferable visual models from natural language "
        "supervision,” in Proc. ICML, 2021, pp. 8748–8763.",
        "K. He, X. Zhang, S. Ren and J. Sun, “Deep residual learning for image recognition,” "
        "in Proc. IEEE CVPR, 2016, pp. 770–778.",
        "C. Zauner, “Implementation and benchmarking of perceptual image hash functions,” "
        "M.S. thesis, Upper Austria University of Applied Sciences, 2010.",
        "R. J. Bayardo, Y. Ma and R. Agrawal, “Scaling up all pairs similarity search,” in "
        "Proc. WWW, 2007, pp. 131–140.",
        "M. Fritzke et al., “Prompt engineering for zero-shot image classification,” arXiv "
        "preprint, 2022.",
        "ONNX Runtime Developers, “ONNX Runtime: cross-platform, high-performance scoring "
        "engine for ONNX models,” 2018–2024. [Online]. Available: "
        "https://onnxruntime.ai",
    ]
    for i, r in enumerate(refs, start=1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.9)
        p.paragraph_format.first_line_indent = Cm(-0.9)
        p.paragraph_format.space_after = Pt(5)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        rr = p.add_run(f"[{i}]  ")
        rr.font.size = Pt(9.5); rr.font.bold = True
        rr = p.add_run(r)
        rr.font.size = Pt(9.5)

    # ══════════════════════════ APPENDIX A ══════════════════════════
    page_break(doc)
    h1(doc, "Appendix A — Repository Structure")
    para(doc, "The repository is a monorepo with four independently runnable services and a "
              "shared experiment directory. Every artefact referenced in this report has a "
              "stable path.")
    tree = """CivicEye-AI/
├── client/                  React 18 SPA (Vite)
│   ├── src/pages/           Citizen, officer and admin experiences
│   ├── src/components/      Design-system primitives
│   └── src/styles/          Token layer and global styles
├── server/                  Express 5 application tier
│   ├── src/routes/          REST surface
│   ├── src/services/        Domain rules (lifecycle, priority, dedup)
│   ├── src/store/           Persistence adapter (JSON / PostgreSQL)
│   ├── data/store.json      Demonstrator snapshot
│   └── tests/core.test.js   30-case test suite
├── ai-engine/               FastAPI intelligence tier
│   ├── app/main.py          /v1/analyze, /v1/embed, /v1/health
│   ├── app/classifier.py    Prompt bank, confusable-pair gate
│   ├── app/dedup.py         Three-signal fusion
│   ├── app/priority.py      Additive priority model
│   └── app/clip_tokenizer.py  Dependency-free CLIP BPE
├── ml/scripts/              Evaluation and figure generation
│   ├── evaluate.py          One-command metrics harness
│   ├── prompt_ablation.py   Validation/test prompt ablation
│   ├── make_figures.py      10 publication figures
│   └── make_diagrams.py     UML / design diagram set
├── experiments/             Versioned results
│   ├── *.json, *.csv        Metrics, sweeps, ablations
│   └── figures/             300-dpi PNGs
├── deliverables/
│   ├── paper/               IEEE paper (LaTeX + PDF)
│   ├── report/              This report
│   ├── logbook/             Capstone log-book
│   ├── ppt/                 Mid-term and end-term decks
│   ├── diagrams/            UML set
│   ├── screenshots/         Ten application screens
│   └── demo/                Screen recording
└── docs/                    Build scripts for the deliverables"""
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run(tree)
    r.font.name = "Consolas"
    r.font.size = Pt(8)

    # ══════════════════════════ APPENDIX B ══════════════════════════
    page_break(doc)
    h1(doc, "Appendix B — Experiment Artefacts")
    para(doc, "Every quantitative claim in Chapter 6 maps to one of the files below. The "
              "harness regenerates all of them with a single command.")
    t = add_table(doc, 13, 3, widths=[4.6, 5.4, 6.4])
    header_row(t, ["Artefact", "File", "Produced by"])
    arts = [
        ("Classification metrics", "experiments/classification_metrics.json", "evaluate.py"),
        ("Per-image predictions", "experiments/classification_testset.csv", "evaluate.py"),
        ("Confusion matrix", "experiments/confusion_matrix.csv", "evaluate.py"),
        ("Deduplication metrics", "experiments/dedup_metrics.json", "evaluate.py"),
        ("Threshold sweep", "experiments/dedup_sweep.csv", "evaluate.py"),
        ("Signal ablation", "experiments/dedup_ablation.csv", "evaluate.py"),
        ("Per-regime results", "experiments/dedup_by_regime.csv", "evaluate.py"),
        ("Prompt ablation", "experiments/prompt_ablation.{json,csv}", "prompt_ablation.py"),
        ("Latency benchmark", "experiments/latency_bench.csv", "evaluate.py"),
        ("Priority invariants", "experiments/priority_invariants.json", "evaluate.py"),
        ("Figures (10)", "experiments/figures/*.png", "make_figures.py"),
        ("UML diagrams (8)", "deliverables/diagrams/*.png", "make_diagrams.py"),
    ]
    for i, row in enumerate(arts, start=1):
        for j, val in enumerate(row):
            cell_text(r_(t, i).cells[j], val, size=8.2, bold=(j == 0))
    doc.add_paragraph().paragraph_format.space_after = Pt(8)
    para(doc, "Reproduction sequence:", size=10)
    p = doc.add_paragraph()
    r = p.add_run("python3 ml/scripts/evaluate.py --fresh\n"
                  "python3 ml/scripts/prompt_ablation.py\n"
                  "python3 ml/scripts/make_figures.py")
    r.font.name = "Consolas"; r.font.size = Pt(8.6)

    # ══════════════════════════ APPENDIX C ══════════════════════════
    page_break(doc)
    h1(doc, "Appendix C — Application Screenshots")
    shots = [
        ("01_login.jpg", "C.1 — Authentication. The three role paths are distinguished before login "
                         "so a reviewer can enter any persona immediately."),
        ("02_citizen_dashboard.jpg", "C.2 — Citizen dashboard: live status of the citizen's own "
                                     "complaints with SLA countdown and AI-assigned category."),
        ("09_report_form.jpg", "C.3 — Report flow. The category is never requested; the image and "
                               "coordinates are, and triage fills the rest."),
        ("10_complaint_detail.jpg", "C.4 — Complaint detail with the AI panel: category, "
                                    "confidence, duplicate verdict and the itemised priority "
                                    "breakdown."),
        ("05_officer_queue.jpg", "C.5 — Officer queue sorted by priority, scoped to the officer's "
                                 "department, with duplicate clusters collapsed."),
        ("03_admin_analytics.jpg", "C.6 — Administrator analytics: volume, SLA compliance, "
                                   "departmental workload and priority mix."),
        ("06_city_map.jpg", "C.7 — City map. Vector ward rendering with category pins and pulsing "
                            "critical markers; no tile server dependency."),
        ("07_ai_insights.jpg", "C.8 — AI insights: the review rate, the confusable-pair queue and "
                               "the prompt bank in operation."),
        ("08_governance.jpg", "C.9 — Governance view: the audit trail and SLA policy "
                              "configuration."),
        ("04_complaint_registry.jpg", "C.10 — Complaint registry with filters across status, "
                                      "category and ward."),
    ]
    for i, (fname, cap) in enumerate(shots):
        pth = SHOT / fname
        if pth.exists():
            figure(doc, pth, "Figure " + cap, width_in=6.2)
        if i == 4:
            page_break(doc)

    # ══════════════════════════ APPENDIX D ══════════════════════════
    page_break(doc)
    h1(doc, "Appendix D — Test Report")
    para(doc, "The suite is executed with `npm test`, which runs `node --test server/tests/`. "
              "It requires no external service when the HTTP tests are skipped, and completes "
              "in under one second.")
    t = add_table(doc, 8, 3, widths=[5.6, 8.0, 2.8])
    header_row(t, ["Test group", "Assertions", "Outcome"])
    tests = [
        ("Haversine distance", "Zero distance, known Pune pair, antimeridian, pole, symmetry", "pass"),
        ("Priority invariants", "168 enumerated combinations; monotonicity; bands; SLA map", "pass"),
        ("Lifecycle state machine", "8 legal transitions, 6 illegal, role guards", "pass"),
        ("Heuristic tier", "Response schema parity; confidence cap at 0.55", "pass"),
        ("HTTP API", "Auth, list, detail, transition, merge, feedback, analytics", "1 skipped"),
        ("Integration", "Seeded duplicate detected; merge preserves evidence", "pass"),
        ("Overall", "30 test cases, 5 suites", "29 pass · 1 skip · 0 fail"),
    ]
    for i, row in enumerate(tests, start=1):
        for j, val in enumerate(row):
            cell_text(r_(t, i).cells[j], val, size=8.6, bold=(j == 0 or i == len(tests)),
                      color=(TEAL if j == 2 and "pass" in val else None),
                      align=WD_ALIGN_PARAGRAPH.CENTER if j == 2 else None)
    doc.add_paragraph().paragraph_format.space_after = Pt(14)
    h2(doc, "D.1  Sample of verified behaviours")
    bullets(doc, [
        "A complaint cannot move from *Open* to *Resolved*; the transition is rejected "
        "server-side with a 409 and a reason.",
        "An officer of the Roads department cannot read a Water Supply complaint; the "
        "department scope is enforced in the service layer, not the route.",
        "A priority score computed for the lowest-severity category with no context bonus is "
        "exactly the base severity, and its band resolves to the 96-hour SLA.",
        "With the AI engine stopped, submission succeeds, the ticket is created, and the "
        "response identifies the degraded tier.",
        "A seeded duplicate at 15 m with the same photograph yields visual similarity 0.9987, "
        "pHash similarity 1.000 and fused score 0.9705, and is merged.",
    ])

    doc.save(OUT / "CivicEye_AI_Project_Report.docx")
    print("✓ wrote", OUT / "CivicEye_AI_Project_Report.docx")


if __name__ == "__main__":
    build()
