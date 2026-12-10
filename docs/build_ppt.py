"""
Build the mid-term and end-term capstone presentation decks.

    python3 docs/build_ppt.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pptx import Presentation
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt, Emu

from ppt_lib import (  # noqa: E402
    ACCENT, AMBER, BG, CM, DIA, DM, FIG, H, INK, LM, MUTED, OUT, PA, PANEL, PANEL2,
    ROSE, SHOT, TEAL, W, WHITE, accent_bar, blank, bullets, card, footer, header,
    kpi, notes, pic, table, txbox,
)

STUDENTS = "Mazin Ansari · Pawan Kumar Singh · Ayush Mahajan · Chaitanya Purkar"
GUIDE = "Dr. Vitthal Sadashiv Gutte"
TITLE = "CivicEye AI"
SUBTITLE = "An AI-Powered Smart Civic Issue Detection and Management System"


def pct(x):
    return f"{100*x:.1f}%"


def title_slide(prs, kicker, tagline):
    s = blank(prs)
    # decorative panel (kept inside the canvas)
    g = s.shapes.add_shape(1, Inches(8.35), Inches(0.55), Inches(4.1), Inches(4.1))
    g.fill.solid(); g.fill.fore_color.rgb = PANEL
    g.line.fill.background(); g.shadow.inherit = False
    t = g.text_frame
    t.word_wrap = True
    t.vertical_anchor = MSO_ANCHOR.MIDDLE
    for i, (txt, sz, col, bold) in enumerate([
            ("one photo", 17, MUTED, False),
            ("↓", 15, ACCENT, True),
            ("one vision pass", 17, MUTED, False),
            ("↓", 15, ACCENT, True),
            ("three decisions", 17, TEAL, True),
            ("↓", 15, ACCENT, True),
            ("one routed work order", 17, WHITE, True)]):
        p_ = t.paragraphs[0] if i == 0 else t.add_paragraph()
        p_.alignment = PP_ALIGN.CENTER
        r = p_.add_run(); r.text = txt
        r.font.size = Pt(sz); r.font.color.rgb = col
        r.font.bold = bold; r.font.name = "Segoe UI"
    accent_bar(s, Inches(1.0), Inches(1.55), Inches(1.1), Inches(0.09), ACCENT)
    txbox(s, Inches(1.0), Inches(1.85), Inches(11.0), Inches(0.4),
          kicker.upper(), size=13, bold=True, color=ACCENT)
    txbox(s, Inches(1.0), Inches(2.25), Inches(11.4), Inches(1.1),
          TITLE, size=64, bold=True, color=WHITE)
    txbox(s, Inches(1.0), Inches(3.35), Inches(9.8), Inches(1.0),
          SUBTITLE, size=21, color=TEAL, line=1.25)
    txbox(s, Inches(1.0), Inches(4.55), Inches(9.8), Inches(0.35),
          tagline, size=13, color=MUTED, )
    accent_bar(s, Inches(1.0), Inches(5.15), Inches(11.3), Inches(0.012),
               RGBColor_(0xD9, 0xD9, 0xD9))
    txbox(s, Inches(1.0), Inches(5.35), Inches(6.4), Inches(0.4),
          "Department of Computer Engineering & Technology", size=12, color=INK)
    txbox(s, Inches(1.0), Inches(5.68), Inches(6.4), Inches(0.4),
          "Dr. Vishwanath Karad MIT World Peace University, Pune", size=12, color=MUTED)
    txbox(s, Inches(1.0), Inches(6.1), Inches(6.4), Inches(0.4),
          "Academic Year 2026 – 2027", size=11, color=RGBColor_(0x59, 0x59, 0x59))
    txbox(s, Inches(7.6), Inches(5.35), Inches(4.8), Inches(0.35),
          "Submitted by", size=10, color=MUTED, align=PP_ALIGN.RIGHT)
    txbox(s, Inches(7.6), Inches(5.6), Inches(4.8), Inches(0.75),
          STUDENTS, size=12, color=INK, align=PP_ALIGN.RIGHT, line=1.3)
    txbox(s, Inches(7.6), Inches(6.15), Inches(4.8), Inches(0.35),
          "Guide: " + GUIDE, size=11, color=MUTED, align=PP_ALIGN.RIGHT)
    return s


def RGBColor_(r, g, b):
    from pptx.dml.color import RGBColor
    return RGBColor(r, g, b)


def section_slide(prs, num, title, sub):
    s = blank(prs)
    card(s, Inches(1.1), Inches(2.35), Inches(11.2), Inches(2.6), PANEL)
    accent_bar(s, Inches(1.6), Inches(2.85), Inches(0.9), Inches(0.07), ACCENT)
    txbox(s, Inches(1.6), Inches(3.1), Inches(1.2), Inches(0.6),
          f"{num:02d}", size=36, bold=True, color=PANEL2)
    txbox(s, Inches(2.9), Inches(3.05), Inches(8.6), Inches(0.7),
          title, size=34, bold=True, color=WHITE)
    txbox(s, Inches(2.92), Inches(3.75), Inches(8.4), Inches(0.7),
          sub, size=15, color=MUTED, line=1.3)
    return s


# ══════════════════════════════════════════════════════════════════════════
def build_midterm():
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    n = 0

    def N():
        nonlocal n
        n += 1
        return n

    title_slide(prs, "Mid-Term Review · LCA1", "Requirements, design and the plan")
    notes(prs.slides[-1], "Introduce the team in one line each, then move quickly — "
                          "the committee has 15 minutes. State the problem in one "
                          "sentence before the first content slide.")
    N()

    # 2 — the problem
    s = blank(prs); header(s, "The problem", "A broken footpath is cheap. The paperwork is not.", N())
    bullets(s, Inches(0.9), Inches(2.1), Inches(6.1), Inches(4.2), [
        ("Duplication", "Eight citizens report the same defect. Eight tickets enter the queue."),
        ("Triage latency", "A blocked storm drain and a faded road marking share one FIFO queue."),
        ("Opacity", "No status, no estimate, no reason. Citizens stop reporting."),
    ], size=15, space=16)
    kpi(s, Inches(7.4), Inches(2.1), Inches(2.5), Inches(1.55), "~24", "departments to route between", AMBER)
    kpi(s, Inches(10.1), Inches(2.1), Inches(2.5), Inches(1.55), "3", "failure modes, all measurable", ROSE)
    kpi(s, Inches(7.4), Inches(3.85), Inches(2.5), Inches(1.55), "0", "structure in a phone call", MUTED)
    kpi(s, Inches(10.1), Inches(3.85), Inches(2.5), Inches(1.55), "manual", "every decision today", MUTED)
    footer(s, "Derived from five citizen interviews and one municipal engineer interview (Jul 2026)")
    notes(s, "Do not read the bullets. Tell one concrete story: the footpath reported "
             "eight times, crew dispatched twice, seven tickets manually closed. Then "
             "say the number that matters: the manual steps are where the latency lives.")

    # 3 — gap
    s = blank(prs); header(s, "Gap analysis", "Three literatures, no system", N())
    card(s, Inches(0.9), Inches(2.05), Inches(3.7), Inches(2.35), PANEL)
    txbox(s, Inches(1.15), Inches(2.28), Inches(3.2), Inches(0.4), "VISION RESEARCH", size=10, bold=True, color=ACCENT)
    txbox(s, Inches(1.15), Inches(2.65), Inches(3.2), Inches(0.5), "Pothole & waste detectors", size=15, bold=True, color=WHITE)
    txbox(s, Inches(1.15), Inches(3.12), Inches(3.2), Inches(1.1),
          "High accuracy on curated data. Single-task, closed-set, detector-centric — "
          "returns a box, not a ticket.", size=11, color=MUTED, line=1.25)
    card(s, Inches(4.82), Inches(2.05), Inches(3.7), Inches(2.35), PANEL)
    txbox(s, Inches(5.07), Inches(2.28), Inches(3.2), Inches(0.4), "E-GOVERNANCE", size=10, bold=True, color=TEAL)
    txbox(s, Inches(5.07), Inches(2.65), Inches(3.2), Inches(0.5), "Grievance portals", size=15, bold=True, color=WHITE)
    txbox(s, Inches(5.07), Inches(3.12), Inches(3.2), Inches(1.1),
          "Digitised the form, not the decision. Category chosen by the citizen, "
          "dedup done by hand.", size=11, color=MUTED, line=1.25)
    card(s, Inches(8.74), Inches(2.05), Inches(3.7), Inches(2.35), PANEL)
    txbox(s, Inches(8.99), Inches(2.28), Inches(3.2), Inches(0.4), "GEOSPATIAL", size=10, bold=True, color=AMBER)
    txbox(s, Inches(8.99), Inches(2.65), Inches(3.2), Inches(0.5), "Near-duplicate search", size=15, bold=True, color=WHITE)
    txbox(s, Inches(8.99), Inches(3.12), Inches(3.2), Inches(1.1),
          "Hashing, embeddings, proximity — each evaluated alone, each on a friendly "
          "dataset.", size=11, color=MUTED, line=1.25)
    card(s, Inches(0.9), Inches(4.65), Inches(11.54), Inches(1.25), PANEL2)
    txbox(s, Inches(1.2), Inches(4.92), Inches(10.9), Inches(0.8),
          "No documented system integrates classification + hybrid deduplication + "
          "transparent priority + live lifecycle — and reports its abstention behaviour.",
          size=17, bold=True, color=WHITE, line=1.3)
    footer(s, "Gap confirmed against 18 retained papers and 4 deployed platforms")
    notes(s, "The gap is integration, not innovation. Say explicitly: we are not "
             "claiming a new model. We are claiming the first system that puts the "
             "existing pieces together and measures itself.")

    # 4 — objectives
    s = blank(prs); header(s, "Objectives", "Five objectives, five acceptance tests", N())
    rows = [["", "Objective", "Acceptance test"],
            ["O1", "Classify into 6 categories with no training data", "Macro-F1 > 0.70"],
            ["O2", "Suppress duplicates using visual + geospatial signals", "F1 > 0.90 on 4 regimes"],
            ["O3", "Transparent priority score + department + SLA", "Invariants pass 100%"],
            ["O4", "Three-role app with live state propagation", "End-to-end from cold start"],
            ["O5", "Every claim reproducible", "One command regenerates all metrics"]]
    table(s, Inches(0.9), Inches(2.05), Inches(11.54), rows,
          col_w=[0.7, 6.4, 4.4], size=13, row_h=Inches(0.62))
    footer(s, "Each objective is verified in Chapter 6 of the report; O5 is what makes the other four defensible")
    notes(s, "Walk down the acceptance-test column, not the objective column. The "
             "committee cares whether we can prove it, not whether we planned it.")

    # 5 — architecture
    s = blank(prs); header(s, "System architecture", "Three tiers, four trust boundaries", N())
    pic(s, FIG / "fig_architecture.png", Inches(0.9), Inches(1.95), Inches(11.54), Inches(3.9))
    bullets(s, Inches(0.9), Inches(6.0), Inches(11.5), Inches(0.9), [
        ("AI is a separate process", "buys replaceability and the L2/L3 degradation tiers, costs one network hop."),
        ("One embedding, two tasks", "classification and deduplication structurally cannot disagree."),
    ], size=12, space=4)
    notes(s, "Predict the obvious question and answer it first: why three services for "
             "a capstone project? Because a monolith cannot demonstrate graceful "
             "degradation, and degradation is a requirement, not a nicety.")

    # 6 — UML
    s = blank(prs); header(s, "Design artefacts", "Use cases, schema, lifecycle", N())
    pic(s, DIA / "fig_usecase.png", Inches(0.75), Inches(1.95), Inches(6.0), Inches(4.5))
    pic(s, DIA / "fig_state.png", Inches(6.95), Inches(2.05), Inches(5.5), Inches(1.9))
    bullets(s, Inches(7.05), Inches(4.15), Inches(5.3), Inches(2.3), [
        "5 states, 8 legal transitions, 3 back-edges",
        "Transitions validated server-side — a forged request cannot skip a state",
        "Every transition appends to an immutable history",
    ], size=12, space=9)
    notes(s, "The committee asked in the synopsis review for the full SE diagram set. "
             "Mention that all eight are in the report: use case, ERD, DFD L0/L1, "
             "sequence, class, state machine, Gantt.")

    # 7 — schema
    s = blank(prs); header(s, "Data model", "Six entities, one central table", N())
    pic(s, DIA / "fig_erd.png", Inches(0.9), Inches(1.9), Inches(9.6), Inches(4.65))
    card(s, Inches(10.7), Inches(1.95), Inches(1.75), Inches(4.5), PANEL)
    txbox(s, Inches(10.9), Inches(2.15), Inches(1.4), Inches(0.4), "KEY CHOICE", size=9, bold=True, color=ACCENT)
    txbox(s, Inches(10.9), Inches(2.45), Inches(1.4), Inches(3.8),
          "The embedding lives on the complaint row, not in a separate vector index.\n\n"
          "A 3 km spatial pre-filter cuts candidates to a handful before any vector "
          "math.", size=10, color=MUTED, line=1.25)
    notes(s, "Anticipate the scalability question here: at a few hundred thousand "
             "rows the pre-filter is enough; beyond that an ANN index becomes necessary "
             "and is listed as future work.")

    # 8 — plan
    s = blank(prs); header(s, "Project plan", "Twelve months, two assessment gates", N())
    pic(s, DIA / "fig_gantt.png", Inches(0.9), Inches(1.9), Inches(11.4), Inches(3.35))
    kpi(s, Inches(0.9), Inches(5.4), Inches(3.6), Inches(1.25), "4.8/6", "objectives met at mid-term", TEAL)
    kpi(s, Inches(4.75), Inches(5.4), Inches(3.6), Inches(1.25), "0", "schedule slips to date", TEAL)
    kpi(s, Inches(8.6), Inches(5.4), Inches(3.6), Inches(1.25), "11", "risks logged & mitigated", AMBER)
    notes(s, "Be honest about the plan: the mid-term gate is requirements and design, "
             "and both are frozen. Implementation began in November with the "
             "architecture already signed off.")

    # 9 — risks
    s = blank(prs); header(s, "Risk register", "What can go wrong, and what we do about it", N())
    rows = [["Risk", "Impact", "Mitigation"],
            ["Zero-shot confuses adjacent classes", "High", "Abstention contract + confusable-pair gate"],
            ["Dedup merges distinct defects", "High", "Thresholds tuned for precision; officer confirms"],
            ["CPU latency exceeds budget", "Medium", "Measured 145 ms/image; one shared forward pass"],
            ["AI engine down at demo time", "Medium", "Three-tier degradation (L1/L2/L3)"],
            ["Evaluation contamination", "High", "Val/test split enforced in code; test scored once"]]
    table(s, Inches(0.9), Inches(2.05), Inches(11.54), rows,
          col_w=[4.6, 1.4, 5.5], size=12.5, row_h=Inches(0.6))
    footer(s, "11 risks logged in the SRS; the five above are the ones that shaped the architecture")
    notes(s, "R1 is the honest one. We already know from the feasibility study that "
             "drainage and water leak sit close in CLIP space. We are planning for it "
             "rather than discovering it in April.")

    # 10 — what's next
    s = blank(prs); header(s, "Next steps", "From design to measurement", N())
    steps = [
        ("NOV – DEC", "Backend + AI engine", "Auth, lifecycle, dedup, priority, ONNX pipeline"),
        ("JAN – FEB", "Frontend + realtime", "Three role experiences, Socket.IO rooms, analytics"),
        ("MAR", "Evaluation harness", "Held-out set, 4-regime pair set, ablations"),
        ("APR – MAY", "Paper + final report", "IEEE paper, report, demo video, viva"),
    ]
    y = Inches(2.05)
    for i, (when, what, detail) in enumerate(steps):
        card(s, Inches(0.9), y, Inches(11.54), Inches(1.0), PANEL if i % 2 == 0 else BG)
        txbox(s, Inches(1.15), y + Inches(0.3), Inches(1.6), Inches(0.4), when,
              size=11, bold=True, color=ACCENT)
        txbox(s, Inches(2.85), y + Inches(0.22), Inches(3.5), Inches(0.5), what,
              size=15, bold=True, color=WHITE)
        txbox(s, Inches(6.5), y + Inches(0.3), Inches(5.7), Inches(0.5), detail,
              size=11.5, color=MUTED)
        y += Inches(1.08)
    footer(s, "Mid-term gate: requirements and design frozen · End-term gate: measured system + paper")
    notes(s, "Close on the evaluation plan, not on features. The distinguishing thing "
             "about this project is that April is reserved for measurement, not for "
             "finishing the app.")

    # 11 — thank you
    s = blank(prs)
    accent_bar(s, Inches(1.0), Inches(2.9), Inches(1.1), Inches(0.09), ACCENT)
    txbox(s, Inches(1.0), Inches(3.2), Inches(11.0), Inches(1.0), "Thank you", size=48, bold=True, color=WHITE)
    txbox(s, Inches(1.0), Inches(4.15), Inches(11.0), Inches(0.5),
          "Questions — and the design decisions we would most like challenged.",
          size=17, color=MUTED)
    footer(s, TITLE + " · Mid-term review · " + GUIDE)
    notes(s, "Invite the hard question. If the committee does not ask about the "
             "abstention rate, raise it yourself — it is the strongest part of the design.")

    prs.save(OUT / "CivicEye_Midterm.pptx")
    print("✓ wrote", OUT / "CivicEye_Midterm.pptx", f"({len(prs.slides.__iter__.__self__._sldIdLst)} slides)")





# ══════════════════════════════════════════════════════════════════════════
def build_endterm():
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    n = 0

    def N():
        nonlocal n
        n += 1
        return n

    title_slide(prs, "End-Term Review · LCA2 + LCA3",
                "Implementation, measurement and what the numbers actually say")
    notes(prs.slides[-1], "90-second framing: the system works, and more importantly it "
                          "measures itself honestly. Signal up front that there is one "
                          "negative result and it is the most interesting finding.")
    N()

    # 2 — headline numbers
    s = blank(prs); header(s, "Headline", "What the system actually achieves", N())
    kpi(s, Inches(0.9), Inches(2.0), Inches(2.7), Inches(1.75),
        pct(CM["top1_accuracy"]), "top-1 accuracy · n = 87", ACCENT, "held-out, 6 classes")
    kpi(s, Inches(3.75), Inches(2.0), Inches(2.7), Inches(1.75),
        pct(CM["accuracy_auto_accepted"]), "accuracy on auto-accepted", TEAL,
        "at " + pct(CM["auto_accept_coverage"]) + " coverage")
    kpi(s, Inches(6.6), Inches(2.0), Inches(2.7), Inches(1.75),
        f"{DM['operating_metrics']['f1']:.3f}", "duplicate-detection F1", AMBER,
        f"P {DM['operating_metrics']['precision']:.3f} · R {DM['operating_metrics']['recall']:.3f}")
    kpi(s, Inches(9.45), Inches(2.0), Inches(2.7), Inches(1.75),
        f"{LM['p50']:.0f} ms", "p50 end-to-end latency", ROSE, f"p95 {LM['p95']:.0f} ms · CPU only")
    card(s, Inches(0.9), Inches(4.1), Inches(11.25), Inches(1.55), PANEL)
    txbox(s, Inches(1.25), Inches(4.35), Inches(10.6), Inches(1.1),
          "The honest contract is a pair, not a single number: the system answers " +
          pct(CM["auto_accept_coverage"]) + " of queries automatically and is right " +
          pct(CM["accuracy_auto_accepted"]) + " of the time on those. The remaining " +
          pct(CM["review_rate"]) + " go to a human review queue.", size=15, color=INK, line=1.35)
    footer(s, "Every number reproducible: python3 ml/scripts/evaluate.py --fresh")
    notes(s, "Lead with the pair, not the 73.6%. If someone quotes 73.6% back at you, "
             "correct them gently: that is raw accuracy including abstentions. The "
             "operational number is 85.3% at 86.2% coverage.")

    # 3 — pipeline
    s = blank(prs); header(s, "How it works", "One vision pass, three decisions", N())
    pic(s, FIG / "fig_pipeline.png", Inches(0.9), Inches(2.1), Inches(11.4), Inches(2.9))
    bullets(s, Inches(0.9), Inches(5.25), Inches(11.4), Inches(1.5), [
        ("Shared embedding,", "classification and deduplication cannot disagree about the image."),
        ("Abstention is a feature,", "two rules (confidence floor, confusable-pair margin) convert doubt into a review ticket."),
        ("Additive priority,", "P = base + confidence + density + duplicate, fully explained to the officer."),
    ], size=12.5, space=6)
    notes(s, "Point at the middle box: the same 512-d vector feeds tasks 1 and 2. "
             "That is the architectural claim and it is measurable — 166 ms p50 for "
             "the whole thing.")

    # 4 — classification detail
    s = blank(prs); header(s, "Classification", "Confusion is structured, not random", N())
    pic(s, FIG / "fig_confusion_matrix.png", Inches(0.75), Inches(1.95), Inches(6.3), Inches(4.4))
    rows = [["Class", "P", "R", "F1"]]
    for k, m in CM["per_class"].items():
        rows.append([k.replace("_", " "), f"{m['precision']:.2f}", f"{m['recall']:.2f}",
                     f"{m['f1']:.2f}"])
    table(s, Inches(7.3), Inches(2.05), Inches(5.0), rows,
          col_w=[2.2, 1.0, 1.0, 1.0], size=11, row_h=Inches(0.4))
    txbox(s, Inches(7.3), Inches(5.0), Inches(5.0), Inches(1.4),
          "Five of six classes above 0.88 F1.\nDrainage is the exception — and it is "
          "the most informative result in the project.", size=12, color=MUTED, line=1.35)
    footer(s, "Review column = abstentions · ECE " + f"{CM['ece']:.3f}" + " (temperature-scaled softmax, τ = 100)")
    notes(s, "Do not hide the drainage row. Say: one class fails, we know exactly why, "
             "and we characterised it. That transition leads into the negative-result "
             "slide, which is the strongest part of the viva.")

    # 5 — negative result
    s = blank(prs); header(s, "Negative result", "The failure we chose to document", N())
    card(s, Inches(0.9), Inches(2.0), Inches(5.55), Inches(4.3), PANEL)
    txbox(s, Inches(1.2), Inches(2.22), Inches(5.0), Inches(0.4), "WHAT HAPPENS", size=10, bold=True, color=ROSE)
    txbox(s, Inches(1.2), Inches(2.55), Inches(5.0), Inches(3.5),
          "15 drainage images presented.\n\n"
          "5 → water leak\n3 → footpath\n7 → review (abstained)\n0 → drainage\n\n"
          "F1 = 0.000. The prompt ablation that improved every other class did not "
          "move this number.", size=13, color=INK, line=1.45)
    card(s, Inches(6.75), Inches(2.0), Inches(5.4), Inches(2.05), PANEL)
    txbox(s, Inches(7.05), Inches(2.2), Inches(4.8), Inches(0.4), "WHY", size=10, bold=True, color=AMBER)
    txbox(s, Inches(7.05), Inches(2.52), Inches(4.8), Inches(1.4),
          "A blocked drain and a standing leak both render as dark water over "
          "textured ground. Prompt design cannot manufacture a distinction the "
          "embedding space does not contain.", size=11.5, color=INK, line=1.3)
    card(s, Inches(6.75), Inches(4.25), Inches(5.4), Inches(2.05), PANEL2)
    txbox(s, Inches(7.05), Inches(4.45), Inches(4.8), Inches(0.4), "WHAT WE DID INSTEAD", size=10, bold=True, color=TEAL)
    txbox(s, Inches(7.05), Inches(4.77), Inches(4.8), Inches(1.4),
          "Declared drainage ↔ water_leak a confusable pair: ambiguous input "
          "abstains with both departments attached. No test-set tuning.", size=11.5, color=INK, line=1.3)
    footer(s, "The temptation was to lower the threshold until images flipped — that would have raised the headline and made the system less honest")
    notes(s, "This is the slide that earns trust. Say the sentence exactly: the system "
             "does not classify drains correctly, and this report says so. Then give "
             "the fix: a small fine-tuned head on the frozen embedding.")

    # 6 — dedup
    s = blank(prs); header(s, "Duplicate detection", "Evaluated per regime, not on a friendly average", N())
    pic(s, FIG / "fig_dedup_ablation.png", Inches(0.75), Inches(2.0), Inches(6.0), Inches(3.3))
    rows = [["Regime", "Pairs", "F1"],
            ["re-upload", "87", "1.000"],
            ["same defect, diff. photo", "57", "0.702"],
            ["distinct, far apart", "57", "1.000"],
            ["cross-class, near", "20", "0.950"]]
    table(s, Inches(7.1), Inches(2.1), Inches(5.1), rows,
          col_w=[3.0, 1.0, 1.0], size=11.5, row_h=Inches(0.46))
    txbox(s, Inches(7.1), Inches(4.5), Inches(5.1), Inches(1.9),
          "At the shipped operating point: P " + f"{DM['operating_metrics']['precision']:.4f}" +
          ", R " + f"{DM['operating_metrics']['recall']:.4f}" +
          ", F1 " + f"{DM['operating_metrics']['f1']:.4f}" +
          ".\nOne false merge in 207 negative pairs — the error direction that matters.",
          size=12, color=MUTED, line=1.35)
    footer(s, "A geofence alone matches the F1 but with 20 false merges instead of 1")
    notes(s, "The ablation is the argument for the architecture. A geofence alone gets "
             "0.935 F1 — but twenty false merges. Precision is the currency here, "
             "because a false merge hides a real defect from a crew.")

    # 7 — prompt ablation
    s = blank(prs); header(s, "Prompt engineering", "A model-sized lever, zero training", N())
    pic(s, FIG / "fig_prompt_ablation.png", Inches(0.9), Inches(2.0), Inches(6.2), Inches(3.4))
    rows = [["Split", "v1 generic", "v2 discriminative"],
            ["Validation acc", f"{PA['v1_baseline']['val']['accuracy']:.3f}",
             f"{PA['v2_discriminative']['val']['accuracy']:.3f}"],
            ["Validation F1", f"{PA['v1_baseline']['val']['macro_f1']:.3f}",
             f"{PA['v2_discriminative']['val']['macro_f1']:.3f}"],
            ["Test acc", f"{PA['v1_baseline']['test']['accuracy']:.3f}",
             f"{PA['v2_discriminative']['test']['accuracy']:.3f}"],
            ["Test F1", f"{PA['v1_baseline']['test']['macro_f1']:.3f}",
             f"{PA['v2_discriminative']['test']['macro_f1']:.3f}"]]
    table(s, Inches(7.3), Inches(2.15), Inches(4.9), rows,
          col_w=[2.2, 1.35, 1.75], size=11.5, row_h=Inches(0.52))
    txbox(s, Inches(7.3), Inches(4.9), Inches(4.9), Inches(1.5),
          "+" + f"{PA['v2_discriminative']['test']['macro_f1'] - PA['v1_baseline']['test']['macro_f1']:.3f}" +
          " test macro-F1 from rewriting text.\nPrompts tuned on validation; test scored once.",
          size=12, color=INK, line=1.4)
    footer(s, "Six discriminative prompts per class, each naming the evidence that separates it from its neighbour")
    notes(s, "This is the best return per unit of effort in the whole project: text "
             "change, no gradient step, +0.24 macro-F1 on a test split that was never "
             "touched during tuning.")

    # 8 — latency
    s = blank(prs); header(s, "Latency", "CPU-only, inside the interactive budget", N())
    pic(s, FIG / "fig_latency.png", Inches(0.9), Inches(2.0), Inches(6.4), Inches(3.5))
    rows = [["Statistic", "ms"]]
    for k, lbl in [("p50", "p50"), ("p90", "p90"), ("p95", "p95"), ("p99", "p99")]:
        rows.append([lbl, f"{LM[k]:.1f}"])
    table(s, Inches(7.6), Inches(2.15), Inches(4.4), rows,
          col_w=[2.0, 1.5], size=12, row_h=Inches(0.5))
    txbox(s, Inches(7.6), Inches(4.55), Inches(4.5), Inches(1.8),
          "p99 is only " + f"{LM['p99']-LM['p50']:.0f}" + " ms above p50 — the signature "
          "of one dominant operation, not contention.\n\nDeduplication against 40 "
          "candidates adds ≈21 ms.", size=12, color=MUTED, line=1.35)
    footer(s, "Measured on a laptop-class CPU with no GPU · 40 warm runs · 3 km pre-filter active")
    notes(s, "If asked about scale: the pre-filter keeps the candidate set small, and "
             "the tail stays tight. At ten times the volume the AI tier scales "
             "horizontally because it is stateless.")

    # 9 — robustness
    s = blank(prs); header(s, "Robustness", "The error budget is semantic, not photometric", N())
    pic(s, FIG / "fig_robustness.png", Inches(0.9), Inches(2.0), Inches(5.6), Inches(3.3))
    bullets(s, Inches(6.9), Inches(2.15), Inches(5.3), Inches(3.9), [
        ("Low light", "0.0 pp change. Not a photometric problem."),
        ("Motion blur", "improves 3.4 pp — a sampling artefact of n = 87, reported as such."),
        ("Conclusion", "spend effort on representation and prompts, not image enhancement."),
    ], size=13.5, space=18)
    footer(s, "A useful negative result: it redirects the engineering effort")
    notes(s, "Be careful here: the blur improvement is not a real gain. Say plainly "
             "that with 87 images a 3-point swing is inside the noise, and the "
             "defensible claim is only that degradation does not hurt.")

    # 10 — screens
    s = blank(prs); header(s, "The system", "Three roles, one store, live propagation", N())
    pic(s, SHOT / "02_citizen_dashboard.jpg", Inches(0.75), Inches(1.95), Inches(3.85), Inches(2.4))
    pic(s, SHOT / "05_officer_queue.jpg", Inches(4.75), Inches(1.95), Inches(3.85), Inches(2.4))
    pic(s, SHOT / "03_admin_analytics.jpg", Inches(8.75), Inches(1.95), Inches(3.85), Inches(2.4))
    txbox(s, Inches(0.75), Inches(4.45), Inches(3.85), Inches(0.4), "Citizen", size=12, bold=True, color=ACCENT)
    txbox(s, Inches(4.75), Inches(4.45), Inches(3.85), Inches(0.4), "Officer", size=12, bold=True, color=TEAL)
    txbox(s, Inches(8.75), Inches(4.45), Inches(3.85), Inches(0.4), "Administrator", size=12, bold=True, color=AMBER)
    pic(s, SHOT / "10_complaint_detail.jpg", Inches(0.75), Inches(4.9), Inches(5.9), Inches(1.95))
    pic(s, SHOT / "06_city_map.jpg", Inches(6.85), Inches(4.9), Inches(5.75), Inches(1.95))
    footer(s, "10 screens in the report appendix · 45-second demo recording in deliverables/demo/")
    notes(s, "Do not demo blind. This slide is the map: point at the AI panel on the "
             "detail view — category, confidence, duplicate verdict, itemised priority "
             "— then go live for the report → merge → officer flow.")

    # 11 — testing
    s = blank(prs); header(s, "Verification", "30 test cases, invariant-based priority proof", N())
    rows = [["Suite", "Cases", "Result"],
            ["Geospatial edge cases", "6", "pass"],
            ["Priority invariants", "168", "pass"],
            ["Lifecycle state machine", "9", "pass"],
            ["Heuristic tier (L2)", "5", "pass"],
            ["HTTP API", "9", "1 skipped"],
            ["Integration (seeded dup)", "2", "pass"]]
    table(s, Inches(0.9), Inches(2.1), Inches(6.4), rows,
          col_w=[3.6, 1.2, 1.6], size=12, row_h=Inches(0.52))
    card(s, Inches(7.7), Inches(2.1), Inches(4.45), Inches(3.5), PANEL)
    txbox(s, Inches(8.0), Inches(2.32), Inches(3.9), Inches(0.4), "WHY INVARIANTS", size=10, bold=True, color=ACCENT)
    txbox(s, Inches(8.0), Inches(2.65), Inches(3.9), Inches(2.7),
          "There is no ground-truth priority to score against — it is a municipal "
          "policy. So we prove properties instead: monotonicity in each input, range "
          "containment, closed band boundaries, consistent SLA mapping.\n\n"
          "All 168 combinations pass.", size=11.5, color=INK, line=1.35)
    footer(s, "npm test → 29 pass · 1 skip · 0 fail · 486 ms")
    notes(s, "The invariants point is worth making explicitly: you cannot validate a "
             "policy decision, but you can prove the implementation honours it. That "
             "is what a public scoring system owes its citizens.")

    # 12 — limitations
    s = blank(prs); header(s, "Limitations", "What this work does not establish", N())
    bullets(s, Inches(0.9), Inches(2.05), Inches(5.6), Inches(4.3), [
        ("Small evaluation set", "87 images, 224 pairs — wide confidence intervals."),
        ("Public, not field, imagery", "first future-work item is a real municipal set."),
        ("Zero-shot ceiling", "drainage needs a fine-tuned head."),
    ], size=13, space=18)
    bullets(s, Inches(6.85), Inches(2.05), Inches(5.4), Inches(4.3), [
        ("Regime B recall 70%", "same-defect duplicates are proposed, not guaranteed."),
        ("Single-city taxonomy", "six categories from one municipal classification."),
        ("Demonstrator persistence", "measurements taken on the JSON profile, not PostgreSQL."),
    ], size=13, space=18)
    footer(s, "Stated in Chapter 7 of the report and in the paper's discussion section")
    notes(s, "Volunteer the limitations before the committee finds them. Each one has "
             "either a mitigation in place or a scoped next step.")

    # 13 — contributions
    s = blank(prs); header(s, "Contributions", "What transfers beyond this application", N())
    items = [
        ("01", "An abstention-first accuracy contract", "Coverage + accuracy-on-covered, not a single headline number."),
        ("02", "A single-embedding triage pipeline", "One vision pass serves classification and deduplication."),
        ("03", "Per-regime duplicate evaluation", "Four regimes including the honest hard case."),
        ("04", "A characterised failure with a mitigation", "Confusable-pair gate instead of test-set tuning."),
        ("05", "A reproducible harness", "Every claim regenerates in under ten minutes on a laptop."),
    ]
    y = Inches(2.0)
    for num, head, detail in items:
        card(s, Inches(0.9), y, Inches(11.25), Inches(0.88), PANEL if items.index((num, head, detail)) % 2 == 0 else BG)
        txbox(s, Inches(1.2), y + Inches(0.2), Inches(1.0), Inches(0.5), num,
              size=20, bold=True, color=PANEL2)
        txbox(s, Inches(2.3), y + Inches(0.14), Inches(4.6), Inches(0.6), head,
              size=13.5, bold=True, color=WHITE)
        txbox(s, Inches(7.1), y + Inches(0.2), Inches(4.8), Inches(0.6), detail,
              size=11, color=MUTED)
        y += Inches(0.94)
    footer(s, "Reported in the IEEE-format paper: \"CivicEye AI: A Three-Task Zero-Shot Vision Pipeline…\"")
    notes(s, "This is the slide the committee should remember. Each contribution is a "
             "claim with a measurement behind it, not an aspiration.")

    # 14 — future work
    s = blank(prs); header(s, "Future work", "The three things that would change the numbers", N())
    card(s, Inches(0.9), Inches(2.05), Inches(3.65), Inches(3.4), PANEL)
    txbox(s, Inches(1.2), Inches(2.28), Inches(3.1), Inches(0.4), "NEXT · Q1", size=10, bold=True, color=ACCENT)
    txbox(s, Inches(1.2), Inches(2.6), Inches(3.1), Inches(0.8), "Fine-tuned head", size=16, bold=True, color=WHITE)
    txbox(s, Inches(1.2), Inches(3.3), Inches(3.1), Inches(1.9),
          "A small classifier on the frozen embedding for drainage / water-leak "
          "pairs. Directly converts the F1 = 0 class.", size=11, color=MUTED, line=1.35)
    card(s, Inches(4.85), Inches(2.05), Inches(3.65), Inches(3.4), PANEL)
    txbox(s, Inches(5.15), Inches(2.28), Inches(3.1), Inches(0.4), "NEXT · Q1–Q2", size=10, bold=True, color=TEAL)
    txbox(s, Inches(5.15), Inches(2.6), Inches(3.1), Inches(0.8), "Field dataset", size=16, bold=True, color=WHITE)
    txbox(s, Inches(5.15), Inches(3.3), Inches(3.1), Inches(1.9),
          "One month of real ward complaints to replace public imagery, then re-run "
          "every measurement.", size=11, color=MUTED, line=1.35)
    card(s, Inches(8.8), Inches(2.05), Inches(3.65), Inches(3.4), PANEL)
    txbox(s, Inches(9.1), Inches(2.28), Inches(3.1), Inches(0.4), "NEXT · Q2+", size=10, bold=True, color=AMBER)
    txbox(s, Inches(9.1), Inches(2.6), Inches(3.1), Inches(0.8), "Multilingual prompts", size=16, bold=True, color=WHITE)
    txbox(s, Inches(9.1), Inches(3.3), Inches(3.1), Inches(1.9),
          "Marathi and Hindi banks; the prompt-bank architecture already supports it.",
          size=11, color=MUTED, line=1.35)
    footer(s, "Also scoped: learned priority ranking, mobile offline queue, ANN index for candidate search")
    notes(s, "Keep this short. The point is that each item is a measurement, not a "
             "feature request.")

    # 15 — close
    s = blank(prs)
    accent_bar(s, Inches(1.0), Inches(2.35), Inches(1.1), Inches(0.09), ACCENT)
    txbox(s, Inches(1.0), Inches(2.65), Inches(11.2), Inches(1.9),
          "A civic complaint is a small act of trust.\nThe system's job is not to be right — "
          "it is to be honest\nabout when it is not.",
          size=26, bold=True, color=WHITE, line=1.45)
    txbox(s, Inches(1.0), Inches(5.15), Inches(11.0), Inches(0.5),
          "Thank you · Questions", size=17, color=TEAL)
    footer(s, TITLE + " · End-term review · " + GUIDE)
    notes(s, "End on this and stay quiet. It is the sentence that summarises both the "
             "engineering and the ethics of the project.")

    prs.save(OUT / "CivicEye_Endterm.pptx")
    print("✓ wrote", OUT / "CivicEye_Endterm.pptx",
          f"({len(prs.slides.__iter__.__self__._sldIdLst)} slides)")


if __name__ == "__main__":
    build_midterm()
    build_endterm()
