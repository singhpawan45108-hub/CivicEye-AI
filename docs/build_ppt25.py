"""
Build the 25-slide end-term presentation, in which each of the four members
owns a contiguous block of slides and speaks only that block.

    python3 docs/build_ppt25.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pptx import Presentation
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

from ppt_lib import (  # noqa: E402
    ACCENT, AMBER, BG, DIA, FIG, H, INK, MUTED, PANEL, PANEL2, ROSE, SHOT,
    TEAL, W, WHITE, accent_bar, blank, bullets, card, footer, header, kpi,
    notes, pic, table, txbox,
)

OUT = Path(__file__).resolve().parents[1] / "deliverables" / "ppt"
TITLE = "CivicEye AI"
SUBTITLE = "An AI-Powered Smart Civic Issue Detection and Management System"
GUIDE = "Dr. Vitthal Sadashiv Gutte"

TEAM = [
    ("MAZIN ANSARI", "1032221387",
     "AI Engine · Classification · Deduplication · Evaluation"),
    ("PAWAN KUMAR SINGH", "1032221402",
     "Backend · Lifecycle State Machine · Testing"),
    ("AYUSH MAHAJAN", "1032221418",
     "Front-End · Design System · Real-Time Layer"),
    ("CHAITANYA PURKAR", "1032221431",
     "Taxonomy · Corpus Engineering · Documentation"),
]

PRESENTER = {
    "mazin": TEAM[0][0], "pawan": TEAM[1][0],
    "ayush": TEAM[2][0], "chaitanya": TEAM[3][0], "all": "All four",
}


def speaker_tag(s, who, num):
    """Attribution strip + page number, one per slide, on the bottom rail."""
    label = PRESENTER[who]
    card(s, Inches(0.9), Inches(6.92), Inches(11.54), Inches(0.34), PANEL,
         line=RGBColor(0xD9, 0xD9, 0xD9), radius=0.2)
    txbox(s, Inches(1.1), Inches(7.0), Inches(5.0), Inches(0.22),
          f"PRESENTED BY  ·  {label}", size=9.5, bold=True, color=ACCENT)
    txbox(s, Inches(8.0), Inches(7.0), Inches(4.3), Inches(0.22),
          f"slide {num:02d} of 25", size=9.5, color=MUTED, align=PP_ALIGN.RIGHT)


def build():
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    n = 0

    def HEAD(s, kicker, title):
        """Correct slide number: advance first, then draw the header."""
        nonlocal n
        n += 1
        header(s, kicker, title, n)

    # ══════════════════════════════ 1 — TITLE ═══════════════════════════
    s = blank(prs)
    card(s, Inches(0.9), Inches(1.15), Inches(11.54), Inches(4.3), PANEL)
    accent_bar(s, Inches(1.4), Inches(1.65), Inches(0.9), Inches(0.07), ACCENT)
    txbox(s, Inches(1.4), Inches(1.85), Inches(10.6), Inches(0.35),
          "CAPSTONE PROJECT  ·  END-TERM REVIEW  ·  LCA2", size=11,
          bold=True, color=ACCENT)
    txbox(s, Inches(1.4), Inches(2.25), Inches(10.6), Inches(0.9),
          TITLE, size=46, bold=True, color=WHITE)
    txbox(s, Inches(1.4), Inches(3.2), Inches(10.2), Inches(1.0),
          SUBTITLE, size=17, color=MUTED, line=1.35)
    txbox(s, Inches(1.4), Inches(4.35), Inches(10.6), Inches(0.35),
          f"Under the internal guidance of  {GUIDE}", size=12, bold=True,
          color=WHITE)
    names = "   ·   ".join(t[0].title() for t in TEAM)
    txbox(s, Inches(1.4), Inches(4.75), Inches(10.6), Inches(0.35),
          names, size=12, color=MUTED)
    txbox(s, Inches(0.9), Inches(5.75), Inches(11.54), Inches(0.6),
          "Department of Computer Engineering and Technology\n"
          "MIT World Peace University, Kothrud, Pune 411 038  ·  2026–2027",
          size=11, color=MUTED, align=PP_ALIGN.CENTER, line=1.4)
    n = 1   # the title slide is slide 1; HEAD() advances from here
    notes(s, "All four on stage. Nineteen minutes of content, four minutes of "
             "questions. Say the one-line pitch: CivicEye AI turns a single "
             "civic photograph into a routed, prioritised work order — and "
             "tells you when it does not know.")

    # ══════════════════════════════ 2 — AGENDA ══════════════════════════
    s = blank(prs); HEAD(s, "Agenda", "Four blocks, four owners")
    rows = [["#", "Block", "Slides", "Presented by"],
            ["1", "Problem, gap and objectives", "3 – 5", TEAM[1][0].title()],
            ["2", "Intelligence tier and results", "6 – 12", TEAM[0][0].title()],
            ["3", "Application tier and testing", "13 – 16, 23", TEAM[1][0].title()],
            ["4", "Front-end experience", "17 – 19", TEAM[2][0].title()],
            ["5", "Taxonomy, corpora and outlook", "20 – 22, 24 – 25", TEAM[3][0].title()]]
    table(s, Inches(0.9), Inches(1.95), Inches(11.54), rows,
          col_w=[0.7, 5.0, 2.4, 3.4], size=13, row_h=Inches(0.5))
    txbox(s, Inches(0.9), Inches(5.05), Inches(11.5), Inches(0.8),
          "Each speaker owns a contiguous block and answers questions only on "
          "that block. Handover sentences are printed in the presenter guide.",
          size=12, color=MUTED, line=1.35)
    footer(s, "Slide numbers in this deck match the presenter guide page by page")
    notes(s, "Do not read the table. Say: Pawan opens with the problem, Mazin "
             "takes the intelligence tier, Pawan returns for the backend, Ayush "
             "covers the client, Chaitanya closes. Hand over by slide number so "
             "the panel can follow.")

    # ══════════════════════════ 3 — PROBLEM ═════════════════════════════
    s = blank(prs); HEAD(s, "The problem", "A broken footpath is cheap. "
                                            "The paperwork is not.")
    bullets(s, Inches(0.9), Inches(2.05), Inches(6.3), Inches(4.2), [
        ("Duplication", "Eight citizens photograph the same defect. Eight "
                        "tickets enter the queue, one crew is dispatched twice."),
        ("Triage latency", "A blocked storm drain and a faded road marking "
                           "share one first-in-first-out queue."),
        ("Opacity", "No status, no estimate, no reason. Citizens stop "
                    "reporting, and municipal ground truth dries up."),
    ], size=14.5, space=18)
    kpi(s, Inches(7.5), Inches(2.05), Inches(2.4), Inches(1.5), "~24",
        "departments to route between", AMBER)
    kpi(s, Inches(10.15), Inches(2.05), Inches(2.4), Inches(1.5), "3",
        "failure modes, all measurable", ROSE)
    kpi(s, Inches(7.5), Inches(3.75), Inches(2.4), Inches(1.5), "0",
        "structure in a phone call", MUTED)
    kpi(s, Inches(10.15), Inches(3.75), Inches(2.4), Inches(1.5), "manual",
        "every decision today", MUTED)
    footer(s, "From five citizen interviews and one municipal engineer interview (Jul 2026)")
    speaker_tag(s, "pawan", n)
    notes(s, "Do not read the bullets. Tell one story: the footpath reported "
             "eight times, crew sent twice, seven tickets closed by hand. Then "
             "the sentence that matters — the manual steps are where the "
             "latency lives, not the repair.")

    # ══════════════════════════ 4 — GAP ═════════════════════════════════
    s = blank(prs); HEAD(s, "Gap analysis", "Three literatures, no system")
    for i, (tag, head, body, col) in enumerate([
        ("VISION RESEARCH", "Pothole and waste detectors",
         "High accuracy on curated data. Single-task, closed-set, "
         "detector-centric — returns a box, not a ticket.", ACCENT),
        ("E-GOVERNANCE", "Grievance portals",
         "Digitised the form, not the decision. Category chosen by the "
         "citizen, de-duplication done by hand.", TEAL),
        ("GEOSPATIAL", "Near-duplicate search",
         "Hashing, embeddings and proximity — each evaluated alone, each on a "
         "friendly dataset.", AMBER),
    ]):
        x = Inches(0.9 + i * 3.92)
        card(s, x, Inches(2.0), Inches(3.7), Inches(2.3), PANEL)
        txbox(s, x + Inches(0.25), Inches(2.22), Inches(3.2), Inches(0.3),
              tag, size=9.5, bold=True, color=col)
        txbox(s, x + Inches(0.25), Inches(2.55), Inches(3.2), Inches(0.5),
              head, size=14.5, bold=True, color=WHITE)
        txbox(s, x + Inches(0.25), Inches(3.08), Inches(3.2), Inches(1.1),
              body, size=10.5, color=MUTED, line=1.3)
    card(s, Inches(0.9), Inches(4.6), Inches(11.54), Inches(1.6), PANEL2)
    txbox(s, Inches(1.2), Inches(4.85), Inches(10.9), Inches(1.1),
          "No documented system integrates classification, hybrid "
          "de-duplication, transparent priority and a live lifecycle — "
          "and reports its abstention behaviour on a held-out set.",
          size=16, bold=True, color=WHITE, line=1.35)
    footer(s, "Gap confirmed against 18 retained papers and 4 deployed platforms")
    speaker_tag(s, "pawan", n)
    notes(s, "Say plainly: the gap is integration, not invention. We do not "
             "claim a new model. We claim the first system that assembles the "
             "existing pieces and measures itself honestly.")

    # ══════════════════════════ 5 — OBJECTIVES ══════════════════════════
    s = blank(prs); HEAD(s, "Objectives", "Five objectives, five acceptance tests")
    rows = [["", "Objective", "Acceptance test", "Result"],
            ["O1", "Classify into 6 categories with no training data",
             "Macro-F1 > 0.70", "0.735"],
            ["O2", "Suppress duplicates using visual + geospatial signals",
             "F1 > 0.90 on 4 regimes", "0.934"],
            ["O3", "Transparent priority score + department + SLA",
             "Invariants pass 100 %", "168/168"],
            ["O4", "Three-role app with live state propagation",
             "End-to-end from cold start", "met"],
            ["O5", "Every claim reproducible",
             "One command regenerates all metrics", "met"]]
    table(s, Inches(0.9), Inches(2.0), Inches(11.54), rows,
          col_w=[0.6, 6.0, 3.6, 1.6], size=12.5, row_h=Inches(0.6))
    footer(s, "O5 is what makes the other four defensible — every number on the next slides comes from one command")
    speaker_tag(s, "pawan", n)
    notes(s, "Walk down the result column, not the objective column. The panel "
             "cares whether we can prove it. Then hand over: 'Mazin will show "
             "how each of these numbers was produced.'")

    # ══════════════════════ 6 — ARCHITECTURE ════════════════════════════
    s = blank(prs); HEAD(s, "System architecture", "Three tiers, four trust boundaries")
    pic(s, FIG / "fig_architecture.png", Inches(0.9), Inches(1.85),
        Inches(11.54), Inches(4.0))
    bullets(s, Inches(0.9), Inches(5.95), Inches(11.5), Inches(0.6), [
        ("AI is a separate process", "— buys replaceability and the L2/L3 "
         "degradation tiers, costs exactly one network hop (145 → 166 ms)."),
    ], size=12)
    speaker_tag(s, "mazin", n)
    notes(s, "Point at the four boundaries, do not narrate the boxes. The one "
             "design decision to defend: the model is a service, not a library, "
             "because a library cannot be restarted or replaced per request.")

    # ═════════════════ 7 — ZERO-SHOT CLASSIFICATION ════════════════════
    s = blank(prs); HEAD(s, "Intelligence tier · 1", "Zero-shot classification, no training data")
    bullets(s, Inches(0.9), Inches(2.0), Inches(6.5), Inches(4.3), [
        ("One forward pass", "CLIP ViT-B/32 through ONNX Runtime on CPU "
                             "produces a 512-d embedding."),
        ("Prompt bank", "Each of six categories is described by several "
                        "sentences; prototypes are the mean embedding of each."),
        ("Two tasks, one embedding", "Classification scores the prototypes; "
                                     "de-duplication compares the same vector."),
        ("Why it matters", "A new city needs no labelled dataset — it is "
                           "deployable the day it is installed."),
    ], size=13.5, space=16)
    card(s, Inches(7.75), Inches(2.0), Inches(4.7), Inches(1.5), PANEL2)
    txbox(s, Inches(8.0), Inches(2.18), Inches(4.2), Inches(0.3),
          "PROMPT ABLATION", size=9.5, bold=True, color=ACCENT)
    txbox(s, Inches(8.0), Inches(2.48), Inches(4.2), Inches(0.9),
          "Generic labels → discriminative sentences\n"
          "validation macro-F1  0.564 → 0.792\n"
          "test macro-F1  0.464 → 0.703",
          size=11.5, color=WHITE, line=1.45)
    card(s, Inches(7.75), Inches(3.7), Inches(4.7), Inches(1.6), PANEL)
    txbox(s, Inches(8.0), Inches(3.88), Inches(4.2), Inches(0.3),
          "THE HONEST TRADE", size=9.5, bold=True, color=AMBER)
    txbox(s, Inches(8.0), Inches(4.18), Inches(4.2), Inches(1.0),
          "Zero-shot accuracy is below a fine-tuned detector's ceiling. "
          "We accept that to remove the dataset dependency, and we report "
          "the abstention rate instead of hiding it.",
          size=10.5, color=MUTED, line=1.35)
    footer(s, "Prompt bank: 6 categories × 5–8 sentences, three calibrated thresholds")
    speaker_tag(s, "mazin", n)
    notes(s, "The single most important line: one embedding serves two tasks, "
             "so classification and de-duplication cannot disagree about what "
             "is in the image. If asked 'why not fine-tune', give the trade: "
             "fine-tuning buys accuracy, zero-shot buys deployability in a city "
             "with no labelled data.")

    # ═════════════════════ 8 — ABSTENTION CONTRACT ══════════════════════
    s = blank(prs); HEAD(s, "Intelligence tier · 2", "The accuracy contract: two numbers, not one")
    kpi(s, Inches(0.9), Inches(2.0), Inches(2.65), Inches(1.7), "73.6 %",
        "top-1 accuracy", WHITE, "n = 87, six classes")
    kpi(s, Inches(3.72), Inches(2.0), Inches(2.65), Inches(1.7), "85.3 %",
        "accuracy on auto-accepted", WHITE, "at 86.2 % coverage")
    kpi(s, Inches(6.54), Inches(2.0), Inches(2.65), Inches(1.7), "13.8 %",
        "routed to human review", AMBER, "abstention is a feature")
    kpi(s, Inches(9.36), Inches(2.0), Inches(2.9), Inches(1.7), "0.053",
        "expected calibration error", TEAL, "confidence is trustworthy")
    card(s, Inches(0.9), Inches(4.0), Inches(11.54), Inches(2.1), PANEL2)
    txbox(s, Inches(1.2), Inches(4.2), Inches(10.9), Inches(0.3),
          "THREE ABSTENTION RULES, APPLIED AFTER THE SOFTMAX", size=9.5,
          bold=True, color=ACCENT)
    bullets(s, Inches(1.2), Inches(4.55), Inches(10.9), Inches(1.4), [
        ("Confidence floor", "— below absolute confidence, do not answer."),
        ("Top-2 margin", "— if the best two classes are close, do not answer."),
        ("Confusable-pair margin", "— drainage vs water logging always goes "
                                    "to a joint queue."),
    ], size=12, space=6)
    footer(s, "The citizen is never shown a confident wrong answer — that is the design goal, not an error path")
    speaker_tag(s, "mazin", n)
    notes(s, "If the panel remembers one slide, it is this one. Say: we do not "
             "report a single accuracy number, because a single number hides "
             "the failures. 73.6 % overall, 85.3 % on the 86.2 % we choose to "
             "answer, and 13.8 % we refuse. That refusal is the product.")

    # ═════════════════════ 9 — DEDUPLICATION ════════════════════════════
    s = blank(prs); HEAD(s, "Intelligence tier · 3", "Hybrid de-duplication: visual + geospatial")
    bullets(s, Inches(0.9), Inches(2.0), Inches(6.4), Inches(4.3), [
        ("Three signals", "Cosine similarity of CLIP embeddings, perceptual "
                          "hash distance, and geodesic distance."),
        ("Why hybrid", "Embeddings are blind to location; coordinates are "
                       "blind to viewpoint. Each covers the other's failure."),
        ("Operating point", "80 m radius, 0.65 visual, 0.65 score — chosen by "
                            "grid search on a validation split only."),
        ("Four regimes", "Including a deliberately hard one: same defect, "
                         "different photograph, 200 m apart."),
    ], size=13.5, space=16)
    kpi(s, Inches(7.6), Inches(2.0), Inches(2.35), Inches(1.55), "0.934",
        "F1 at the operating point", WHITE)
    kpi(s, Inches(10.1), Inches(2.0), Inches(2.35), Inches(1.55), "0.992",
        "precision", TEAL)
    kpi(s, Inches(7.6), Inches(3.7), Inches(2.35), Inches(1.55), "0.882",
        "recall", AMBER)
    kpi(s, Inches(10.1), Inches(3.7), Inches(2.35), Inches(1.55), "224",
        "labelled pairs, 4 regimes", MUTED)
    footer(s, "Signal ablation shows no single signal reaches 0.90 alone — the fusion is what earns the score")
    speaker_tag(s, "mazin", n)
    notes(s, "Defend the high precision: a false merge hides a real complaint, "
             "which is worse than showing a duplicate. So the operating point "
             "is chosen for precision and the recall cost is reported.")

    # ═════════════════════ 10 — PRIORITY ════════════════════════════════
    s = blank(prs); HEAD(s, "Intelligence tier · 4", "Priority: additive, auditable, invariant-checked")
    rows = [["Component", "Weight", "What it captures"],
            ["Category severity", "0.40", "A blocked drain before monsoon outranks a faded marking"],
            ["Density in radius", "0.30", "How many reports already cluster around this point"],
            ["Age and SLA pressure", "0.20", "How long the defect has been open against its band"],
            ["Hazard proximity", "0.10", "School, hospital or junction within the radius"],
            ["Total", "1.00", "Weighted sum, bounded 0–100, fully explainable"]]
    table(s, Inches(0.9), Inches(2.0), Inches(11.54), rows,
          col_w=[3.2, 1.3, 7.0], size=12, row_h=Inches(0.58))
    card(s, Inches(0.9), Inches(5.6), Inches(11.54), Inches(0.7), PANEL2)
    txbox(s, Inches(1.15), Inches(5.75), Inches(11.0), Inches(0.4),
          "168 of 168 priority invariants hold: monotonic in severity, "
          "monotonic in age, bounded, and order-stable under weight scaling.",
          size=12.5, bold=True, color=WHITE)
    speaker_tag(s, "mazin", n)
    notes(s, "Point at the officer's stated need: they do not want a score, "
             "they want to know why a ticket is first. The weights are additive "
             "so the app can draw four labelled bars instead of one number.")

    # ═════════════════════ 11 — RESULTS ═════════════════════════════════
    s = blank(prs); HEAD(s, "Results", "What the measurements actually say")
    pic(s, FIG / "fig_confusion_matrix.png", Inches(0.9), Inches(1.95),
        Inches(4.9), Inches(3.5))
    pic(s, FIG / "fig_latency.png", Inches(6.1), Inches(1.95),
        Inches(6.3), Inches(3.5))
    bullets(s, Inches(0.9), Inches(5.6), Inches(11.5), Inches(0.9), [
        ("Confusion is concentrated in one pair", "— drainage vs water "
         "logging; every other cell is near-diagonal."),
        ("Latency is CPU-only and predictable", "— p50 166 ms, p95 220 ms, "
         "p99 242 ms, no GPU anywhere in the measurement."),
    ], size=12, space=8)
    footer(s, "Regime-B recall 70.2 % — the hard duplicate regime, reported rather than averaged away")
    speaker_tag(s, "mazin", n)
    notes(s, "Read the two bullets, not the axes. The panel has seen confusion "
             "matrices before; what they have not seen is a team that names its "
             "weakest cell before being asked.")

    # ═════════════════ 12 — NEGATIVE RESULT ═════════════════════════════
    s = blank(prs); HEAD(s, "Negative result", "The class we cannot separate — and why we kept it")
    card(s, Inches(0.9), Inches(2.0), Inches(5.4), Inches(2.3), PANEL)
    txbox(s, Inches(1.15), Inches(2.2), Inches(4.9), Inches(0.3),
          "WHAT FAILED", size=9.5, bold=True, color=ROSE)
    txbox(s, Inches(1.15), Inches(2.55), Inches(4.9), Inches(1.5),
          "Drainage scores F1 = 0.0. A blocked drain and a standing water "
          "leak both render as dark water over textured ground. Zero-shot "
          "encoders cannot separate them from a single photograph.",
          size=11.5, color=WHITE, line=1.4)
    card(s, Inches(6.5), Inches(2.0), Inches(5.94), Inches(2.3), PANEL2)
    txbox(s, Inches(6.75), Inches(2.2), Inches(5.4), Inches(0.3),
          "WHAT WE DID INSTEAD OF TUNING AGAINST THE TEST SET", size=9.5,
          bold=True, color=TEAL)
    txbox(s, Inches(6.75), Inches(2.55), Inches(5.4), Inches(1.5),
          "A confusable-pair ambiguity gate routes every such image to a "
          "joint drainage / water review queue, and the abstention is "
          "documented as the correct engineering response.",
          size=11.5, color=WHITE, line=1.4)
    card(s, Inches(0.9), Inches(4.55), Inches(11.54), Inches(1.75), PANEL)
    txbox(s, Inches(1.2), Inches(4.78), Inches(10.9), Inches(1.3),
          "A system that reports 73.6 % and hides its zero-scoring class is "
          "worse than one that reports 73.6 % and names it. The gate converts "
          "an unmeasurable failure into a measurable, staffed workflow — "
          "which is the only version a municipality can deploy.",
          size=14, bold=True, color=WHITE, line=1.35)
    speaker_tag(s, "mazin", n)
    notes(s, "The strongest slide in the deck if delivered calmly. Do not "
             "apologise. Say: this is a negative result we chose to publish. "
             "Then hand over to Pawan for the application tier.")

    # ═════════════════════ 13 — BACKEND ═════════════════════════════════
    s = blank(prs); HEAD(s, "Application tier · 1", "Routes, services and one store adapter")
    bullets(s, Inches(0.9), Inches(2.0), Inches(6.5), Inches(4.3), [
        ("Routes are transport only", "— validation and serialisation, no "
                                      "domain rules. Every rule lives in a "
                                      "service that is testable without HTTP."),
        ("One store adapter, two profiles", "PostgreSQL in production, an "
         "indexed in-memory collection with a JSON snapshot for the demo — "
         "identical call sites."),
        ("Why it matters", "The demonstrator starts with one command and the "
                           "production profile needs no code change."),
    ], size=13.5, space=18)
    card(s, Inches(7.6), Inches(2.0), Inches(4.85), Inches(2.55), PANEL)
    txbox(s, Inches(7.85), Inches(2.2), Inches(4.3), Inches(0.3),
          "A BUG AN INTEGRATION TEST FOUND", size=9.5, bold=True, color=AMBER)
    txbox(s, Inches(7.85), Inches(2.55), Inches(4.3), Inches(1.8),
          "A query-planner fast path silently bypassed predicate evaluation, "
          "so a department-scoped query returned other departments' rows. "
          "Found by an integration test, fixed, and a regression test added.",
          size=11, color=WHITE, line=1.4)
    footer(s, "12 REST routes across auth, complaints, analytics and administration")
    speaker_tag(s, "pawan", n)
    notes(s, "Volunteer the bug — it is the most credible thirty seconds in the "
             "whole presentation, because it proves the tests were not written "
             "after the code.")

    # ══════════════════ 14 — LIFECYCLE ══════════════════════════════════
    s = blank(prs); HEAD(s, "Application tier · 2", "The lifecycle is server-enforced")
    rows = [["From", "To", "Who may do it"],
            ["Submitted", "Acknowledged", "Officer (own department)"],
            ["Acknowledged", "In progress", "Officer (own department)"],
            ["In progress", "Resolved", "Officer (own department)"],
            ["Resolved", "Closed", "Citizen confirmation"],
            ["Any open", "Rejected / merged", "Officer or administrator, with a remark"]]
    table(s, Inches(0.9), Inches(2.0), Inches(7.3), rows,
          col_w=[2.4, 2.6, 2.3], size=12, row_h=Inches(0.55))
    card(s, Inches(8.5), Inches(2.0), Inches(3.94), Inches(3.6), PANEL2)
    txbox(s, Inches(8.75), Inches(2.2), Inches(3.4), Inches(0.3),
          "ILLEGAL TRANSITIONS ARE REJECTED", size=9.5, bold=True, color=ACCENT)
    txbox(s, Inches(8.75), Inches(2.55), Inches(3.4), Inches(2.8),
          "8 legal transitions pass.\n"
          "6 illegal transitions return 409.\n"
          "Role scoping returns 403 before the rule is evaluated.\n\n"
          "The state machine is the permission model — there is no "
          "second place where status can change.",
          size=10.5, color=WHITE, line=1.5)
    footer(s, "Every transition writes an immutable audit row: actor, time, remark")
    speaker_tag(s, "pawan", n)
    notes(s, "Emphasise second line: role scoping is checked before the "
             "transition rule, so a wrong-department officer cannot even probe "
             "the state machine.")

    # ══════════════════ 15 — DEGRADATION ════════════════════════════════
    s = blank(prs); HEAD(s, "Application tier · 3", "Three degradation tiers, no dead screen")
    rows = [["Tier", "Condition", "Behaviour"],
            ["L1", "Engine healthy", "Full zero-shot analysis, confidence and abstention"],
            ["L2", "Engine slow or timing out", "Analysis skipped, heuristic category, flagged for review"],
            ["L3", "Engine unreachable", "Complaint accepted, queued, schema identical"],
            ["Client", "Any tier", "Officer sees the tier badge; citizen sees no error"]]
    table(s, Inches(0.9), Inches(2.0), Inches(11.54), rows,
          col_w=[1.1, 3.4, 7.0], size=12.5, row_h=Inches(0.6))
    card(s, Inches(0.9), Inches(5.15), Inches(11.54), Inches(1.15), PANEL2)
    txbox(s, Inches(1.2), Inches(5.35), Inches(10.9), Inches(0.8),
          "The schema never changes across tiers, so the client has no "
          "branching code and the audit trail stays comparable. A complaint "
          "is never lost because the model host is down.",
          size=13, bold=True, color=WHITE, line=1.35)
    speaker_tag(s, "pawan", n)
    notes(s, "The line to land: a municipality will not accept a form that "
             "stops working when a Python process dies. Same schema at every "
             "tier is the whole point.")

    # ══════════════════ 16 — TEST EVIDENCE ══════════════════════════════
    s = blank(prs); HEAD(s, "Testing", "29 pass, 1 skip, 0 fail — in under a second")
    rows = [["Suite", "Cases", "What it protects"],
            ["Haversine geometry", "6", "Zero distance, known pair, symmetry"],
            ["Lifecycle guards", "14", "8 legal and 6 illegal transitions"],
            ["Role scoping", "4", "Cross-department access returns 403"],
            ["Degradation", "3", "L2/L3 schema identical to L1"],
            ["API contract", "3", "Status codes and response shapes"]]
    table(s, Inches(0.9), Inches(2.0), Inches(7.4), rows,
          col_w=[2.6, 1.2, 3.6], size=12, row_h=Inches(0.55))
    kpi(s, Inches(8.6), Inches(2.0), Inches(1.8), Inches(1.4), "29", "pass", TEAL)
    kpi(s, Inches(10.6), Inches(2.0), Inches(1.8), Inches(1.4), "1", "skip", AMBER)
    kpi(s, Inches(8.6), Inches(3.55), Inches(1.8), Inches(1.4), "0", "fail", WHITE)
    kpi(s, Inches(10.6), Inches(3.55), Inches(1.8), Inches(1.4), "<1 s", "runtime", MUTED)
    txbox(s, Inches(8.6), Inches(5.2), Inches(3.8), Inches(0.9),
          "The suite runs with no network, no database and no model — "
          "so it runs on every commit.", size=11, color=MUTED, line=1.35)
    footer(s, "server/tests/core.test.js · the skipped case is the PostgreSQL-profile integration, pending CI")
    speaker_tag(s, "pawan", n)
    notes(s, "Name the skip out loud — one skipped case, and say exactly why. "
             "Unexplained skips are what a panel probes.")

    # ══════════════════ 17 — THREE EXPERIENCES ══════════════════════════
    s = blank(prs); HEAD(s, "Front-end · 1", "Three users, one application")
    for i, (role, head, body) in enumerate([
        ("CITIZEN", "Report in under a minute",
         "Photograph, GPS, submit. No category to choose. Five-stage status "
         "with an SLA countdown."),
        ("OFFICER", "Scan a queue for urgency",
         "Department-scoped, virtualised list. Priority shown as four labelled "
         "bars, so the 'why' is visible."),
        ("ADMINISTRATOR", "Find system-level patterns",
         "KPI panels, category mix, SLA compliance, duplicate merge rate, "
         "ward-level map."),
    ]):
        x = Inches(0.9 + i * 3.92)
        card(s, x, Inches(1.95), Inches(3.7), Inches(2.45), PANEL)
        txbox(s, x + Inches(0.25), Inches(2.15), Inches(3.2), Inches(0.3),
              role, size=9.5, bold=True, color=ACCENT)
        txbox(s, x + Inches(0.25), Inches(2.45), Inches(3.2), Inches(0.55),
              head, size=13.5, bold=True, color=WHITE, line=1.15)
        txbox(s, x + Inches(0.25), Inches(3.05), Inches(3.25), Inches(1.25),
              body, size=10, color=MUTED, line=1.3)
    SHOT_BW = Path(__file__).resolve().parents[1] / "deliverables" / "report" / "assets" / "shot_bw"
    pic(s, SHOT_BW / "02_citizen_dashboard.jpg", Inches(0.9), Inches(4.55),
        Inches(5.6), Inches(1.9))
    pic(s, SHOT_BW / "05_officer_queue.jpg", Inches(6.8), Inches(4.55),
        Inches(5.6), Inches(1.9))
    speaker_tag(s, "ayush", n)
    notes(s, "One sentence per role, then let the screenshots speak. Do not "
             "describe the UI — describe the task each screen removes.")

    # ══════════════════ 18 — DESIGN SYSTEM ═══════════════════════════════
    s = blank(prs); HEAD(s, "Front-end · 2", "A design-token system, not four sets of styles")
    bullets(s, Inches(0.9), Inches(2.0), Inches(6.4), Inches(4.2), [
        ("One token layer", "CSS custom properties for colour, spacing, type "
                            "scale and radius — every component reads tokens, "
                            "never literals."),
        ("Why it matters here", "The same complaint card renders in three "
                                "role experiences; a token change propagates "
                                "everywhere at once."),
        ("Offline by design", "Vector ward map in SVG, system fonts, inline "
                              "icons. No tile server, no font CDN, no icon "
                              "CDN."),
    ], size=13.5, space=18)
    card(s, Inches(7.6), Inches(2.0), Inches(4.85), Inches(3.9), PANEL2)
    txbox(s, Inches(7.85), Inches(2.2), Inches(4.3), Inches(0.3),
          "FIXED DURING REVIEW", size=9.5, bold=True, color=AMBER)
    txbox(s, Inches(7.85), Inches(2.55), Inches(4.3), Inches(3.1),
          "Analytics grid clipped above 1600 px.\n"
          "Cause: a 1fr track with unconstrained content.\n"
          "Fix: minmax(0, 1fr).\n\n"
          "Verified at 360, 768, 1440 and 1600 px.\n\n"
          "Empty and error states are explicit on every list and panel — "
          "a blank screen is treated as a bug.",
          size=10.5, color=WHITE, line=1.5)
    footer(s, "10 screens captured at 1600 × 1000 for the report appendix")
    speaker_tag(s, "ayush", n)
    notes(s, "The clipping bug is worth thirty seconds: it shows the responsive "
             "claim was tested, not asserted.")

    # ══════════════════ 19 — REAL-TIME ══════════════════════════════════
    s = blank(prs); HEAD(s, "Front-end · 3", "Live state without a refresh")
    bullets(s, Inches(0.9), Inches(2.0), Inches(6.4), Inches(4.2), [
        ("Socket.IO rooms", "Scoped by user and by department, so an officer "
                            "only receives events for their own queue."),
        ("Two events only", "status_update and new_complaint. A narrow event "
                            "surface is easier to prove correct."),
        ("Optimistic UI, server truth", "The banner updates immediately; the "
                                        "server response is authoritative and "
                                        "reconciles the row."),
    ], size=13.5, space=18)
    kpi(s, Inches(7.6), Inches(2.0), Inches(2.35), Inches(1.5), "200 ms",
        "max live banner latency", TEAL, "measured across two sessions")
    kpi(s, Inches(10.1), Inches(2.0), Inches(2.35), Inches(1.5), "0",
        "manual refreshes required", WHITE)
    kpi(s, Inches(7.6), Inches(3.65), Inches(4.85), Inches(1.5), "2",
        "events in the whole protocol", MUTED)
    footer(s, "Measured across two browser sessions on one machine; the event carries a version for ordering")
    speaker_tag(s, "ayush", n)
    notes(s, "Keep this short. The point is scope: two events, room-scoped, "
             "versioned. Then hand over to Chaitanya.")

    # ══════════════════ 20 — TAXONOMY ═══════════════════════════════════
    s = blank(prs); HEAD(s, "Taxonomy · 1", "Six categories, mapped to departments")
    rows = [["Category", "Auto-routed to", "SLA band"],
            ["Pothole / road damage", "Road & Infrastructure", "48 h"],
            ["Garbage / waste", "Road & Infrastructure", "24 h"],
            ["Footpath encroachment", "Road & Infrastructure", "96 h"],
            ["Streetlight failure", "Electrical & Streetlight", "72 h"],
            ["Water supply leak", "Water Supply", "12 h"],
            ["Blocked drainage", "Drainage", "24 h"]]
    table(s, Inches(0.9), Inches(1.95), Inches(11.54), rows,
          col_w=[4.2, 5.0, 2.3], size=12.5, row_h=Inches(0.48))
    txbox(s, Inches(0.9), Inches(5.55), Inches(11.5), Inches(0.9),
          "Derived from the municipal grievance classification and reviewed "
          "against the actual department structure, so that a correct "
          "classification is also a correct routing.",
          size=12.5, color=MUTED, line=1.35)
    speaker_tag(s, "chaitanya", n)
    notes(s, "The claim to make: a taxonomy that does not match the department "
             "structure produces correct labels and wrong routing. Ours was "
             "reviewed against the structure, not invented.")

    # ══════════════════ 21 — CORPORA ════════════════════════════════════
    s = blank(prs); HEAD(s, "Taxonomy · 2", "Two corpora, provably disjoint")
    rows = [["Corpus", "Size", "Purpose", "Guarantee"],
            ["Demonstration", "51 complaints", "Seed data for the running app",
             "Real CLIP embeddings + pHash"],
            ["Held-out", "87 images", "Every reported metric",
             "Disjoint from demonstration, by hash"],
            ["Duplicate pairs", "224 pairs", "De-duplication evaluation",
             "Four regimes, including a hard one"]]
    table(s, Inches(0.9), Inches(2.0), Inches(11.54), rows,
          col_w=[2.6, 2.3, 3.6, 3.0], size=12, row_h=Inches(0.6))
    card(s, Inches(0.9), Inches(4.35), Inches(11.54), Inches(1.9), PANEL2)
    txbox(s, Inches(1.2), Inches(4.55), Inches(10.9), Inches(0.3),
          "WHY DISJOINTNESS IS STATED, NOT ASSUMED", size=9.5, bold=True, color=ACCENT)
    txbox(s, Inches(1.2), Inches(4.9), Inches(10.9), Inches(1.2),
          "The demonstration corpus drives the seeded app; the held-out set "
          "produces every number. A shared file would inflate the score "
          "silently. Disjointness is checked by file hash on every "
          "regeneration, and the check is part of the evaluation command.",
          size=12, color=WHITE, line=1.4)
    speaker_tag(s, "chaitanya", n)
    notes(s, "This is the slide that answers 'is the evaluation honest'. Say it "
             "in one line: no file appears in both sets, and a hash check "
             "enforces it on every run.")

    # ══════════════════ 22 — DESIGN ARTEFACTS ════════════════════════════
    s = blank(prs); HEAD(s, "Taxonomy · 3", "Eight design artefacts, one model")
    pic(s, DIA / "fig_erd.png", Inches(0.9), Inches(1.95), Inches(5.5), Inches(3.6))
    pic(s, DIA / "fig_state.png", Inches(6.7), Inches(1.95), Inches(5.7), Inches(3.6))
    bullets(s, Inches(0.9), Inches(5.7), Inches(11.5), Inches(0.9), [
        ("Diagrams are generated, not drawn by hand", "— so they cannot drift "
         "from the schema or the state machine they describe."),
    ], size=12)
    footer(s, "ERD, state, use-case, class, sequence, DFD L0 and L1, Gantt — all 300 dpi for print")
    speaker_tag(s, "chaitanya", n)
    notes(s, "One sentence: the diagrams are generated from the same "
             "definitions the code uses, so the report cannot describe a "
             "system that no longer exists.")

    # ══════════════════ 23 — DEPLOYMENT ══════════════════════════════════
    s = blank(prs); HEAD(s, "Deployment", "One command to a running stack")
    bullets(s, Inches(0.9), Inches(2.0), Inches(6.4), Inches(4.2), [
        ("Compose profile", "API, AI engine, PostgreSQL and Redis brought up "
                            "together; the in-memory profile needs nothing but "
                            "Node."),
        ("Same origin", "The client builds to static assets served by the API, "
                        "which removes cross-origin configuration in "
                        "production."),
        ("Restartable model host", "Because the engine is a separate process, "
                                   "the model can be replaced without touching "
                                   "the application."),
    ], size=13.5, space=18)
    card(s, Inches(7.6), Inches(2.0), Inches(4.85), Inches(2.9), PANEL)
    txbox(s, Inches(7.85), Inches(2.2), Inches(4.3), Inches(0.3),
          "WHAT IS NOT PRODUCTION-READY", size=9.5, bold=True, color=ROSE)
    txbox(s, Inches(7.85), Inches(2.55), Inches(4.3), Inches(2.2),
          "No horizontal autoscaling.\n"
          "No managed secret store.\n"
          "No TLS termination in the demo profile.\n\n"
          "These are named in Chapter 9 and in the limitations slide.",
          size=10.5, color=WHITE, line=1.5)
    speaker_tag(s, "pawan", n)
    notes(s, "Naming what is missing is cheaper than being asked. Read the three "
             "lines on the right, then hand to Chaitanya for the closing block.")

    # ══════════════════ 24 — LIMITATIONS ═════════════════════════════════
    s = blank(prs); HEAD(s, "Limitations & future", "What we would build next, and why")
    bullets(s, Inches(0.9), Inches(2.0), Inches(5.6), Inches(4.2), [
        ("Evaluation size", "87 held-out images is enough to report a "
                            "confidence interval, not enough to certify a "
                            "civic deployment."),
        ("One city", "The taxonomy was reviewed against one municipal "
                     "structure; a second city needs a re-mapping pass."),
        ("No field pilot", "The system was validated on a held-out set, not "
                           "on a live queue with real crews."),
    ], size=12.5, space=16)
    bullets(s, Inches(6.9), Inches(2.0), Inches(5.6), Inches(4.2), [
        ("Fine-tuned head on top", "— keeps the zero-shot cold start and "
                                   "recovers the accuracy ceiling once "
                                   "labelled data exists."),
        ("Multi-image evidence", "— two photographs of one defect, which "
                                 "should separate drainage from water "
                                 "logging."),
        ("Pilot with one ward", "— measure time-to-close, not model accuracy, "
                                "because that is the number the municipality "
                                "buys."),
    ], size=12.5, color=MUTED, space=16)
    footer(s, "Every limitation above is also stated in the report, §10.6 and the Conclusion")
    speaker_tag(s, "chaitanya", n)
    notes(s, "Pair each limitation with the future item that answers it. Do not "
             "list weaknesses without the response — that reads as apologising.")

    # ══════════════════ 25 — CLOSING ═════════════════════════════════════
    s = blank(prs)
    card(s, Inches(0.9), Inches(1.4), Inches(11.54), Inches(3.3), PANEL)
    accent_bar(s, Inches(1.4), Inches(1.85), Inches(0.9), Inches(0.07), ACCENT)
    txbox(s, Inches(1.4), Inches(2.05), Inches(10.6), Inches(0.35),
          "IN ONE SENTENCE", size=11, bold=True, color=ACCENT)
    txbox(s, Inches(1.4), Inches(2.45), Inches(10.5), Inches(1.9),
          "CivicEye AI turns a single civic photograph into a routed, "
          "prioritised and auditable work order — and abstains, visibly and "
          "measurably, when it is not confident.",
          size=22, bold=True, color=WHITE, line=1.4)
    txbox(s, Inches(0.9), Inches(4.95), Inches(11.54), Inches(0.62),
          "Thank you  ·  Questions", size=25, bold=True, color=WHITE,
          align=PP_ALIGN.CENTER)
    txbox(s, Inches(0.9), Inches(5.58), Inches(11.54), Inches(0.72),
          "Dr. Vitthal Sadashiv Gutte  ·  Department of Computer Engineering "
          "and Technology\nMIT World Peace University, Kothrud, Pune 411 038",
          size=10.5, color=MUTED, align=PP_ALIGN.CENTER, line=1.3)
    speaker_tag(s, "all", 25)
    notes(s, "Whoever presented last says the one-sentence line, then invites "
             "questions by block: problem and backend to Pawan, intelligence "
             "to Mazin, client to Ayush, taxonomy and evaluation to Chaitanya.")

    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "CivicEye_Endterm_25.pptx"
    prs.save(path)
    print(f"✓ wrote {path} ({len(prs.slides.__iter__.__self__._sldIdLst)} slides)")
    return path


if __name__ == "__main__":
    build()
