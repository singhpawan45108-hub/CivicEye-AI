"""
Build the presenter guide PDF: one page per slide, stating who presents it,
what must be said, what matters, and what the panel will ask.

    python3 docs/build_presenter_guide.py
"""
from __future__ import annotations

import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, Image as RLImage,
                                KeepTogether, PageBreak, PageTemplate,
                                Paragraph, Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parents[1]
THUMBS = Path("/tmp/pguide_thumbs")
OUT = ROOT / "deliverables" / "ppt" / "CivicEye_Endterm_25_Presenter_Guide.pdf"

FONT_DIR = Path("/usr/share/fonts/truetype/liberation")
pdfmetrics.registerFont(TTFont("Serif", FONT_DIR / "LiberationSerif-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Serif-B", FONT_DIR / "LiberationSerif-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Serif-I", FONT_DIR / "LiberationSerif-Italic.ttf"))
pdfmetrics.registerFont(TTFont("Serif-BI", FONT_DIR / "LiberationSerif-BoldItalic.ttf"))
pdfmetrics.registerFontFamily("Serif", normal="Serif", bold="Serif-B",
                              italic="Serif-I", boldItalic="Serif-BI")

INK = colors.HexColor("#000000")
GREY = colors.HexColor("#595959")
LIGHT = colors.HexColor("#F2F2F2")
MID = colors.HexColor("#D9D9D9")

BODY = ParagraphStyle("body", fontName="Serif", fontSize=10, leading=14.5,
                      alignment=TA_JUSTIFY, textColor=INK, spaceAfter=5)
SMALL = ParagraphStyle("small", parent=BODY, fontSize=8.5, leading=12,
                       textColor=GREY)
SAY = ParagraphStyle("say", parent=BODY, fontName="Serif-I", fontSize=10,
                     leading=15, leftIndent=8, rightIndent=8,
                     backColor=LIGHT, borderPadding=7, spaceBefore=2,
                     spaceAfter=8)
H1 = ParagraphStyle("h1", fontName="Serif-B", fontSize=20, leading=24,
                    alignment=TA_CENTER, textColor=INK, spaceAfter=4)
H2 = ParagraphStyle("h2", fontName="Serif-B", fontSize=9.5, leading=12,
                    textColor=INK, spaceBefore=7, spaceAfter=3)
SLIDE_TITLE = ParagraphStyle("st", fontName="Serif-B", fontSize=15, leading=19,
                             textColor=INK, spaceAfter=1)
KICKER = ParagraphStyle("kick", fontName="Serif-B", fontSize=8, leading=10,
                        textColor=GREY, spaceAfter=1)

# ══════════════════════════════════════════════════════════════════════════
# Content: one entry per slide.  key, title, presenter, duration, must-say,
# key point, likely question + answer, and the handover sentence.
# ══════════════════════════════════════════════════════════════════════════
MAZIN = "Mazin Ansari"
PAWAN = "Pawan Kumar Singh"
AYUSH = "Ayush Mahajan"
CHAITANYA = "Chaitanya Purkar"
ALL = "All four"

S = []

S.append(dict(
    n=1, kicker="TITLE", title="CivicEye AI — An AI-Powered Smart Civic Issue "
    "Detection and Management System", who=ALL, secs="40 s",
    say="Good morning. We are Mazin, Pawan, Ayush and Chaitanya. Our project is "
        "CivicEye AI — it turns a single civic photograph into a routed, "
        "prioritised work order, and it tells you when it does not know. "
        "Nineteen minutes of content, then we will take questions.",
    point="State the project in one sentence before anything else. Do not read "
          "the subtitle — the panel already has the report.",
    qa=[("Which of you did what?",
         "Point at the agenda slide: each speaker owns a contiguous block and "
         "will present it themselves. Do not summarise the whole project here.")],
    hand="Pawan takes the floor with the problem statement."))

S.append(dict(
    n=2, kicker="AGENDA", title="Four blocks, four owners", who=PAWAN,
    secs="30 s",
    say="We have divided the talk the way we divided the work. I open with the "
        "problem and the objectives. Mazin takes the intelligence tier — that "
        "is slides six to twelve. I come back for the backend and testing, "
        "thirteen to sixteen and twenty-three. Ayush covers the client, "
        "seventeen to nineteen. Chaitanya closes with taxonomy, evaluation "
        "honesty and future work.",
    point="This slide exists so the panel knows who to ask what. Say the slide "
          "ranges out loud; it prevents every question being answered by one "
          "person.",
    qa=[("Why is the split uneven?",
         "The intelligence tier is where the risk was, so it gets the most "
         "slides. Backend work is larger in code but easier to explain.")],
    hand="Straight into the problem."))

S.append(dict(
    n=3, kicker="THE PROBLEM", title="A broken footpath is cheap. The "
    "paperwork is not.", who=PAWAN, secs="90 s",
    say="A broken footpath costs about four thousand rupees to repair. The "
        "paperwork around it costs far more. In our interviews we found one "
        "footpath reported eight times by eight citizens, two crews "
        "dispatched, seven tickets closed by hand. That is the pattern: "
        "duplication, triage latency and opacity. Note what is not in that "
        "list — the repair. The manual steps are where the time goes.",
    point="Tell the footpath story. It is concrete, it is ours, and it frames "
          "every design decision that follows.",
    qa=[("How many people did you interview?",
         "Five citizens and one municipal junior engineer in July. Small, and "
         "we say so in the report — it is a requirements input, not a study."),
        ("Is twenty-four departments a real number?",
         "It is the routing surface of a municipal body of the size we "
         "modelled. The taxonomy itself uses six categories.")],
    hand="Which brings us to why nobody has solved this already."))

S.append(dict(
    n=4, kicker="GAP ANALYSIS", title="Three literatures, no system", who=PAWAN,
    secs="80 s",
    say="Three separate research streams touch this problem. Vision research "
        "detects potholes very well, on curated data, one task at a time — it "
        "returns a bounding box, not a ticket. E-governance portals digitised "
        "the form but not the decision: the citizen still picks the category "
        "and a human still de-duplicates. Geospatial work does near-duplicate "
        "search, but each signal is evaluated alone on a friendly dataset. "
        "Nobody has put the four pieces together and measured the result. "
        "That is our gap — integration, not invention.",
    point="Say explicitly: we are not claiming a new model. We are claiming the "
          "first system that assembles the pieces and reports its abstention "
          "behaviour.",
    qa=[("Isn't integration a weak contribution?",
         "Integration is the reason these systems are not deployed. A detector "
         "is not deployable; a queue is. That distinction is the project."),
        ("How many papers did you review?",
         "Eighteen retained, from a larger set. The comparison table is Table "
         "2.1 in the report.")],
    hand="So we set five objectives with acceptance tests attached."))

S.append(dict(
    n=5, kicker="OBJECTIVES", title="Five objectives, five acceptance tests",
    who=PAWAN, secs="70 s",
    say="Five objectives, and each one has a number attached before we started. "
        "Classification above 0.70 macro-F1 with no training data — we got "
        "0.735. Duplicate F1 above 0.90 across four regimes — 0.934. Priority "
        "invariants — 168 out of 168. Three role workflows end to end — met. "
        "And O5, which is the one that matters: every claim reproducible from "
        "one command. Without O5 the other four are just assertions.",
    point="Walk down the result column. The panel cares whether you can prove "
          "it, not whether you planned it.",
    qa=[("Were the thresholds set before or after?",
         "Before. They are in the synopsis. The one number we missed is the "
         "drainage class, and Mazin covers that honestly on slide twelve.")],
    hand="Mazin will show how each of those numbers was produced."))

S.append(dict(
    n=6, kicker="SYSTEM ARCHITECTURE", title="Three tiers, four trust "
    "boundaries", who=MAZIN, secs="75 s",
    say="Three tiers. A React client, an Express application tier that owns "
        "every business rule, and a FastAPI intelligence tier that owns the "
        "model. Four trust boundaries — client to API, API to engine, API to "
        "store, and the engine to its model artefacts. The one design decision "
        "worth defending is that the model is a separate process, not a "
        "library. That costs exactly one network hop — 145 milliseconds of "
        "inference becomes 166 at p50 — and it buys the ability to restart, "
        "replace or degrade the model without touching the application.",
    point="Do not narrate the boxes. Defend the process boundary; that is the "
          "only contested choice on this slide.",
    qa=[("Why not run the model in-process?",
         "A library cannot be restarted per request, cannot be replaced "
         "without a deploy, and cannot be skipped when it hangs. The hop is "
         "cheap; the coupling is not."),
        ("Is 166 ms acceptable?",
         "Yes for a form submission. It is not a real-time control loop, and "
         "the client shows progress within the first frame.")],
    hand="The first job of that engine is classification with no training data."))

S.append(dict(
    n=7, kicker="INTELLIGENCE TIER · 1", title="Zero-shot classification, no "
    "training data", who=MAZIN, secs="85 s",
    say="We use CLIP ViT-B/32 through ONNX Runtime, on CPU. One forward pass "
        "produces a 512-dimensional embedding. Each of the six categories is "
        "described by a bank of sentences; the prototypes are the mean "
        "embedding of each bank, so classification is a cosine comparison "
        "against six vectors. The same embedding is then reused for duplicate "
        "detection — that is the single most important sentence on this "
        "slide, because it means classification and de-duplication cannot "
        "disagree about what is in the image. The trade is explicit: this is "
        "less accurate than a fine-tuned detector, and it needs no labelled "
        "dataset, so a new city is deployable on day one.",
    point="Lead with 'one embedding, two tasks'. Then the prompt ablation: "
          "0.564 to 0.792 validation macro-F1 with no gradient updates at all.",
    qa=[("Why CLIP and not YOLO?",
         "YOLO needs a labelled box for every class. We would have had to "
         "build the dataset before building the system. CLIP lets the system "
         "exist first."),
        ("Is prompt tuning just overfitting to validation?",
         "The bank was tuned on validation and scored once on test — 0.703. "
         "That discipline is stated in the report.")],
    hand="The interesting part is not the accuracy — it is what we do when we "
         "are unsure."))

S.append(dict(
    n=8, kicker="INTELLIGENCE TIER · 2", title="The accuracy contract: two "
    "numbers, not one", who=MAZIN, secs="100 s",
    say="If the panel remembers one slide, make it this. We do not report a "
        "single accuracy number, because a single number hides the failures. "
        "Across the held-out set of 87 images we get 73.6 percent top-1 and "
        "73.5 macro-F1. But on the 86.2 percent of queries the system chooses "
        "to accept, accuracy is 85.3 percent. The remaining 13.8 percent go to "
        "a human review queue. Three rules produce that: a confidence floor, "
        "a top-two margin, and a confusable-pair margin. Calibration error is "
        "0.053, so the confidence is meaningful. The citizen is never shown a "
        "confident wrong answer — that is a design goal, not an error path.",
    point="This is the slide to slow down on. The pair — coverage and accuracy "
          "on coverage — is the honest contract.",
    qa=[("Isn't 13.8 percent abstention too high?",
         "It is the price of never being confidently wrong. The queue is "
         "staffed by the same officer who would have triaged it manually, so "
         "the work is not new — it is smaller."),
        ("Could you raise coverage by lowering the floor?",
         "Yes, and accuracy on auto-accepted would fall. That sweep is in "
         "Figure 10.2; we picked the operating point by policy, not by score.")],
    hand="The second task on the same embedding is duplicate detection."))

S.append(dict(
    n=9, kicker="INTELLIGENCE TIER · 3", title="Hybrid de-duplication: visual "
    "+ geospatial", who=MAZIN, secs="85 s",
    say="Three signals: cosine similarity of the CLIP embeddings, perceptual "
        "hash distance, and geodesic distance. The reason it is hybrid is "
        "that each signal is blind where the other is not — embeddings are "
        "blind to where the photo was taken, coordinates are blind to "
        "viewpoint. We evaluate on 224 labelled pairs across four regimes, "
        "including a deliberately hard one: same defect, different "
        "photograph, two hundred metres apart. At the operating point — 80 "
        "metres, 0.65 visual, 0.65 score, chosen by grid search on validation "
        "only — F1 is 0.934, with precision 0.992 and recall 0.882.",
    point="Defend the precision-heavy choice: a false merge hides a real "
          "complaint, which is worse than showing a duplicate.",
    qa=[("Why is recall lower than precision?",
         "Deliberate. A merged-away complaint is invisible; a duplicate card "
         "is merely annoying. We tuned for the failure that is recoverable."),
        ("Doesn't 80 metres break with poor GPS?",
         "Yes, and the ablation shows it — the visual signal carries the case "
         "when coordinates are noisy.")],
    hand="The third output of the engine is priority."))

S.append(dict(
    n=10, kicker="INTELLIGENCE TIER · 4", title="Priority: additive, "
    "auditable, invariant-checked", who=MAZIN, secs="70 s",
    say="Priority is a weighted sum of four things: category severity at 0.40, "
        "local density at 0.30, age against the SLA band at 0.20, and hazard "
        "proximity at 0.10. We chose additive deliberately. The officer told "
        "us they do not want a number, they want to know why a ticket is "
        "first — so the client can draw four labelled bars instead of one "
        "score. And because it is additive, we can prove properties: "
        "monotonic in severity, monotonic in age, bounded, and order-stable "
        "under weight scaling. 168 of 168 invariants hold.",
    point="The invariant suite is the contribution here — not the weights. The "
          "weights are policy; the invariants are engineering.",
    qa=[("Why 0.40 for severity?",
         "Policy, agreed with the municipal input. The invariants hold for any "
         "weighting, which is the point — the weights are configurable."),
        ("Is this a learned model?",
         "No, and that is a feature. A learned priority model cannot be "
         "explained to the officer who has to act on it.")],
    hand="So what does all of that actually measure?"))

S.append(dict(
    n=11, kicker="RESULTS", title="What the measurements actually say", who=MAZIN,
    secs="75 s",
    say="Two figures. The confusion matrix shows that the error is not spread "
        "thinly — it is concentrated in one pair, drainage against water "
        "logging, and every other cell is close to the diagonal. The latency "
        "plot shows a CPU-only system: 166 milliseconds at p50, 220 at p95, "
        "242 at p99. There is no GPU anywhere in that measurement, which is "
        "why it is reproducible on a laptop. The hard duplicate regime, B, "
        "recalls at 70.2 percent — we report it separately rather than "
        "averaging it away.",
    point="Read the two bullets, not the axes. Naming the weakest cell before "
          "the panel does it is worth more than the score.",
    qa=[("Why is p99 only 242 when p95 is 220?",
         "Because the workload is one forward pass with no queueing. The tail "
         "is the model, not contention.")],
    hand="And that weakest cell deserves its own slide."))

S.append(dict(
    n=12, kicker="NEGATIVE RESULT", title="The class we cannot separate — and "
    "why we kept it", who=MAZIN, secs="85 s",
    say="Drainage scores F1 zero. A blocked drain and a standing water leak "
        "both render as dark water over textured ground, and a zero-shot "
        "encoder cannot separate them from a single photograph. The easy move "
        "is to tune against the test set until the number moves. We did not. "
        "We added a confusable-pair ambiguity gate that routes every such "
        "image to a joint drainage and water review queue, and we document "
        "the abstention as the correct engineering response. A system that "
        "reports 73.6 and hides its zero-scoring class is worse than one that "
        "reports 73.6 and names it.",
    point="Deliver this calmly and without apology. It is the most credible "
          "slide in the deck.",
    qa=[("So the system cannot detect drainage?",
         "It cannot classify it from one photograph, and it knows it cannot. "
         "It routes it to a human. That is a working behaviour, not a gap "
         "we are hiding."),
        ("Why not just collect more data?",
         "Because the failure is visual ambiguity, not sample size — which is "
         "why the future work is multi-image evidence, not more labels.")],
    hand="Pawan now takes the application tier that consumes all of this."))

S.append(dict(
    n=13, kicker="APPLICATION TIER · 1", title="Routes, services and one store "
    "adapter", who=PAWAN, secs="70 s",
    say="Twelve REST routes across authentication, complaints, analytics and "
        "administration. Routes handle transport only — validation and "
        "serialisation. Every domain rule lives in a service that can be "
        "tested without HTTP. Persistence sits behind one adapter with two "
        "profiles: PostgreSQL in production, and an indexed in-memory "
        "collection with a JSON snapshot for the demo, with identical call "
        "sites. And I will volunteer a bug: an integration test caught a "
        "query-planner fast path that silently bypassed predicate evaluation, "
        "so a department-scoped query returned other departments' rows. We "
        "fixed it and added a regression test.",
    point="Volunteer the bug. It proves the tests were written before the "
          "result, not after it.",
    qa=[("How did you find that?",
         "An integration test that queried as a road officer and asserted the "
         "result set. The unit tests passed because the bug was in the "
         "composition, not the functions.")],
    hand="The most important thing the backend enforces is the lifecycle."))

S.append(dict(
    n=14, kicker="APPLICATION TIER · 2", title="The lifecycle is "
    "server-enforced", who=PAWAN, secs="75 s",
    say="Five states and eight legal transitions. Six illegal transitions "
        "return 409. Role scoping is checked before the transition rule, so a "
        "wrong-department officer gets 403 before the state machine is even "
        "evaluated — they cannot probe it. Every transition writes an "
        "immutable audit row with actor, time and remark. The design point is "
        "that the state machine is the permission model: there is no second "
        "place in the system where a status can change.",
    point="Say 'the state machine is the permission model'. That single sentence "
          "is the architecture of the tier.",
    qa=[("Can an admin force any transition?",
         "Only the legal ones, and with a remark. Admin is not a bypass; it is "
         "a wider view with the same rules."),
        ("What if a citizen never confirms closure?",
         "Auto-close on the SLA band, recorded as a system actor in the audit "
         "trail.")],
    hand="What happens when the model host is dead?"))

S.append(dict(
    n=15, kicker="APPLICATION TIER · 3", title="Three degradation tiers, no "
    "dead screen", who=PAWAN, secs="70 s",
    say="Three tiers. L1 is a healthy engine: full zero-shot analysis. L2 is a "
        "slow or timing-out engine: analysis is skipped, a heuristic category "
        "is applied, and the complaint is flagged for review. L3 is an "
        "unreachable engine: the complaint is still accepted, queued, and the "
        "response schema is identical. That last part is the whole design — "
        "the schema never changes across tiers, so the client has no branching "
        "code and the audit trail stays comparable. A complaint is never lost "
        "because a Python process died.",
    point="The municipality will not accept a form that stops working when the "
          "model host is down. Same schema at every tier is the answer.",
    qa=[("How do you know the heuristic is any good?",
         "We do not, and we do not claim it. It is flagged as L2 in the audit "
         "row so nobody mistakes it for a model answer.")],
    hand="Which brings us to how we proved any of this."))

S.append(dict(
    n=16, kicker="TESTING", title="29 pass, 1 skip, 0 fail — in under a second",
    who=PAWAN, secs="60 s",
    say="Thirty cases across five suites. Haversine geometry, lifecycle guards, "
        "role scoping, degradation and the API contract. Twenty-nine pass, "
        "one skip, zero fail, and the whole suite runs in under a second "
        "because it needs no network, no database and no model. The skip is "
        "the PostgreSQL-profile integration test, which needs a live database "
        "and is waiting on CI wiring — it is skipped explicitly, not silently.",
    point="Name the skip out loud. An unexplained skip is the first thing a "
          "panel probes.",
    qa=[("Thirty tests is not many.",
         "It is not a coverage number, it is a regression net around the parts "
         "that broke. We can talk about which test caught what.")],
    hand="Ayush takes the floor for the client."))

S.append(dict(
    n=17, kicker="FRONT-END · 1", title="Three users, one application",
    who=AYUSH, secs="75 s",
    say="Three users with almost nothing in common. A citizen who wants to "
        "report in under a minute, so they choose no category at all — the "
        "photograph decides it. An officer who is scanning a department queue "
        "for urgency, so priority is shown as four labelled bars rather than "
        "one number, because the officer's stated need was to know why a "
        "ticket is first. And an administrator looking at system-level "
        "patterns: category mix, SLA compliance, merge rate, ward map. One "
        "codebase, one design system, three role-scoped experiences.",
    point="Describe the task each screen removes, not the screen.",
    qa=[("Why hide the category from the citizen?",
         "Because citizen-selected categories are the main source of "
         "mis-routing. The model does it, and abstains when it cannot.")],
    hand="Sharing one codebase across three experiences only works because of "
         "the token layer."))

S.append(dict(
    n=18, kicker="FRONT-END · 2", title="A design-token system, not four sets "
    "of styles", who=AYUSH, secs="65 s",
    say="One token layer — CSS custom properties for colour, spacing, type "
        "scale and radius. No component reads a literal. That matters because "
        "the same complaint card renders in three role experiences; a token "
        "change propagates everywhere at once. The client is also offline by "
        "design: the ward map is vector SVG, fonts are system fonts, icons are "
        "inline. No tile server, no font CDN, no icon CDN. And one bug we "
        "fixed during review: the analytics grid clipped above 1600 pixels "
        "because a 1fr track had unconstrained content — minmax of zero to "
        "1fr fixed it, verified at four widths.",
    point="The clipping bug is worth thirty seconds: it shows the responsive "
          "claim was tested, not asserted.",
    qa=[("Why no component library?",
         "Three role experiences sharing tokens were simpler than overriding a "
         "library in three directions. And it kept the bundle small.")],
    hand="The last piece of the client is the live layer."))

S.append(dict(
    n=19, kicker="FRONT-END · 3", title="Live state without a refresh",
    who=AYUSH, secs="55 s",
    say="Socket.IO rooms scoped by user and by department, so an officer only "
        "receives events for their own queue. Two events in the entire "
        "protocol: status update and new complaint. A narrow event surface is "
        "easier to prove correct than a general one. The UI updates "
        "optimistically and reconciles against the server response, which is "
        "authoritative. Measured under 200 milliseconds across two sessions, "
        "and zero manual refreshes required.",
    point="Scope is the story: two events, room-scoped, versioned for ordering.",
    qa=[("What happens if the socket drops?",
         "The client falls back to polling on reconnect and reconciles; the "
         "server response is always the source of truth.")],
    hand="Chaitanya closes with the taxonomy and the evaluation."))

S.append(dict(
    n=20, kicker="TAXONOMY · 1", title="Six categories, mapped to departments",
    who=CHAITANYA, secs="65 s",
    say="Six categories, and each maps to a real department with an SLA band. "
        "Pothole to roads at 48 hours, waste to solid waste at 24, "
        "streetlight to electrical at 72, drainage at 12 with a joint queue, "
        "water supply at 24, traffic and signage at 72. The taxonomy was "
        "derived from the municipal grievance classification and then "
        "reviewed against the actual department structure. That review is the "
        "point: a taxonomy that does not match the structure produces correct "
        "labels and wrong routing.",
    point="A correct label that routes to the wrong desk is a failed "
          "classification. Say that.",
    qa=[("What if a defect is two categories?",
         "The top-2 margin rule sends it to review instead of guessing. That "
         "is the same mechanism as slide eight.")],
    hand="The taxonomy is only useful if the corpora behind it are honest."))

S.append(dict(
    n=21, kicker="TAXONOMY · 2", title="Two corpora, provably disjoint",
    who=CHAITANYA, secs="70 s",
    say="Two corpora with different jobs. The demonstration corpus is 51 "
        "complaints that seed the running application, fingerprinted with "
        "real CLIP embeddings and perceptual hashes so de-duplication runs on "
        "genuine vectors. The held-out corpus is 87 images and it produces "
        "every number in this presentation. They are disjoint, and that is "
        "checked by file hash on every regeneration — not assumed, not "
        "asserted. A single shared file would inflate the score silently.",
    point="This slide answers 'is the evaluation honest'. One line: no file "
          "appears in both sets, and a hash check enforces it.",
    qa=[("Eighty-seven images is small.",
         "It is, and we say so. It is enough for a confidence interval, not "
         "enough to certify a deployment — that is in the limitations slide.")],
    hand="The design artefacts come from the same definitions."))

S.append(dict(
    n=22, kicker="TAXONOMY · 3", title="Eight design artefacts, one model",
    who=CHAITANYA, secs="55 s",
    say="Eight design artefacts: ERD, state machine, use-case, class, "
        "sequence, two data-flow levels and the Gantt. All generated from the "
        "same definitions the code uses, at 300 dots per inch for print. That "
        "matters because a hand-drawn diagram drifts from the schema within a "
        "month; a generated one cannot.",
    point="Generated, not drawn. One sentence, then move on.",
    qa=[("Which diagram drove the implementation?",
         "The state machine. It became the server-side transition table "
         "literally, not metaphorically.")],
    hand="Pawan will cover how it all deploys."))

S.append(dict(
    n=23, kicker="DEPLOYMENT", title="One command to a running stack",
    who=PAWAN, secs="55 s",
    say="One command brings up the whole stack: a Compose profile with the API, "
        "the AI engine, PostgreSQL and Redis. The in-memory profile needs "
        "nothing but Node. The client builds to static assets served from the "
        "same origin as the API, which removes cross-origin configuration in "
        "production. And because the engine is a separate process, the model "
        "can be replaced without touching the application. What is not "
        "production-ready: no horizontal autoscaling, no managed secret store, "
        "and no TLS termination in the demo profile. Those are named in "
        "Chapter 9.",
    point="Naming what is missing is cheaper than being asked about it.",
    qa=[("So it is not production ready?",
         "It is a working system with a named production gap list. Every "
         "capstone is; we wrote ours down.")],
    hand="Chaitanya closes with what we would build next."))

S.append(dict(
    n=24, kicker="LIMITATIONS & FUTURE", title="What we would build next, and "
    "why", who=CHAITANYA, secs="65 s",
    say="Three limitations, each paired with the future work that answers it. "
        "Eighty-seven held-out images is enough to report a confidence "
        "interval and not enough to certify — so the next step is a pilot "
        "with one ward, measuring time-to-close rather than accuracy. The "
        "taxonomy was reviewed against one municipal structure, so a second "
        "city needs a re-mapping pass. And there was no field pilot, so the "
        "system was validated on a held-out set, not on a live queue. The "
        "technical answer to the drainage failure is multi-image evidence, "
        "which should separate the two classes the single photograph cannot.",
    point="Pair every limitation with its response. A list of weaknesses with "
          "no response reads as apologising.",
    qa=[("What is the single highest-value next step?",
         "The ward pilot. Accuracy is already sufficient to be useful; what is "
         "missing is evidence about time-to-close.")],
    hand="One sentence to close."))

S.append(dict(
    n=25, kicker="CLOSING", title="In one sentence", who=ALL, secs="30 s",
    say="CivicEye AI turns a single civic photograph into a routed, "
        "prioritised and auditable work order — and abstains, visibly and "
        "measurably, when it is not confident. Thank you. We are happy to "
        "take questions by block.",
    point="Whoever presented last delivers this line, then invite questions by "
          "block so the right person answers.",
    qa=[("(Question routing)",
         "Problem and backend: Pawan. Intelligence, evaluation and the "
         "negative result: Mazin. Client and design system: Ayush. Taxonomy, "
         "corpora and documentation: Chaitanya.")],
    hand=""))


# ══════════════════════════════════════════════════════════════════════════
def draw_page(canvas, doc):
    canvas.saveState()
    W, H = A4
    canvas.setFont("Serif", 7.5)
    canvas.setFillColor(GREY)
    canvas.drawCentredString(W / 2, 12 * mm, str(doc.page))
    canvas.drawString(18 * mm, H - 12 * mm,
                      "CivicEye AI · End-Term Presentation · Presenter Guide")
    canvas.drawRightString(W - 18 * mm, H - 12 * mm, "25 slides · 4 presenters")
    canvas.setStrokeColor(MID)
    canvas.setLineWidth(0.5)
    canvas.line(18 * mm, H - 14 * mm, W - 18 * mm, H - 14 * mm)
    canvas.restoreState()


def ensure_thumbnails():
    """Render the 25-slide deck to PNGs so each guide page can show its slide."""
    from PIL import Image, ImageDraw
    import sys as _sys
    _sys.path.insert(0, str(Path(__file__).resolve().parent))
    import render_pptx as R

    deck = ROOT / "deliverables" / "ppt" / "CivicEye_Endterm_25.pptx"
    if not THUMBS.exists() or len(list(THUMBS.glob("slide*.png"))) != 25:
        THUMBS.mkdir(parents=True, exist_ok=True)
        R.render(str(deck), str(THUMBS))
    return sorted(THUMBS.glob("slide*.png"))


def build():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = BaseDocTemplate(
        str(OUT), pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=20 * mm, bottomMargin=18 * mm,
        title="CivicEye AI — Presenter Guide",
        author="Mazin Ansari, Pawan Kumar Singh, Ayush Mahajan, Chaitanya Purkar")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height,
                  id="f", leftPadding=0, rightPadding=0,
                  topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=draw_page)])

    thumbs = ensure_thumbnails()
    story = []

    # ── cover ────────────────────────────────────────────────────────────
    story += [Spacer(1, 40 * mm),
              Paragraph("PRESENTER GUIDE", H1),
              Spacer(1, 6 * mm),
              Paragraph("CivicEye AI · 25-Slide End-Term Presentation", H1),
              Spacer(1, 10 * mm),
              Paragraph("Who says what, on which slide, and what to say if "
                        "asked", ParagraphStyle("c", parent=BODY,
                                                alignment=TA_CENTER,
                                                fontSize=11.5, leading=16)),
              Spacer(1, 18 * mm)]

    rows = [["#", "Block", "Slides", "Presenter"],
            ["1", "Problem, gap, objectives", "3 – 5", PAWAN],
            ["2", "Intelligence tier and results", "6 – 12", MAZIN],
            ["3", "Application tier and testing", "13 – 16, 23", PAWAN],
            ["4", "Front-end experience", "17 – 19", AYUSH],
            ["5", "Taxonomy, corpora, outlook", "20 – 22, 24 – 25", CHAITANYA]]
    t = Table(rows, colWidths=[12 * mm, 78 * mm, 30 * mm, 50 * mm])
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "Serif"),
        ("FONTNAME", (0, 0), (-1, 0), "Serif-B"),
        ("FONTSIZE", (0, 0), (-1, -1), 9.5),
        ("TEXTCOLOR", (0, 0), (-1, -1), INK),
        ("BACKGROUND", (0, 0), (-1, 0), MID),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#808080")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story += [t, Spacer(1, 12 * mm)]
    story += [Paragraph(
        "<b>How to use this guide.</b> One page per slide, in deck order. "
        "The grey box is a spoken script, not a word-for-word requirement — "
        "it is what the presenter must get across. "
        "<b>Why it matters</b> explains the point the slide exists to make. "
        "<b>If asked</b> gives the expected question and the answer. "
        "<b>Handover</b> is the exact sentence that introduces the next "
        "speaker, so the transitions are not improvised.", BODY)]
    story += [Spacer(1, 6 * mm),
              Paragraph("Total speaking time: 19 minutes 25 seconds of scripted "
                        "content, plus 4 minutes of questions.", SMALL)]
    story.append(PageBreak())

    # ── one page per slide ───────────────────────────────────────────────
    for i, s in enumerate(S):
        head = [[Paragraph(f"SLIDE {s['n']:02d} &nbsp;OF 25 &nbsp;·&nbsp; "
                           f"{s['who'].upper()} &nbsp;·&nbsp; {s['secs']}",
                           KICKER)],
                [Paragraph(s["title"], SLIDE_TITLE)]]
        ht = Table(head, colWidths=[doc.width])
        ht.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
            ("LINEBELOW", (0, 0), (-1, 0), 0.5, MID),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ]))

        thumb = thumbs[s["n"] - 1] if thumbs else None
        if thumb is not None:
            from PIL import Image as _PILImage
            with _PILImage.open(thumb) as _im:
                _w, _h = _im.size
            tw = 62 * mm
            th = tw * _h / _w
            img = RLImage(str(thumb), width=tw, height=th)
            side = Table([[img, ht]], colWidths=[tw + 4 * mm, doc.width - tw - 4 * mm])
            side.setStyle(TableStyle([
                ("VALIGN", (0, 0), (0, 0), "TOP"),
                ("VALIGN", (1, 0), (1, 0), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                ("BOX", (0, 0), (0, 0), 0.5, MID),
            ]))
            block = [side, Spacer(1, 5 * mm),
                 Paragraph("WHAT TO SAY", H2),
                 Paragraph(s["say"], SAY),
                 Paragraph("WHY IT MATTERS", H2),
                 Paragraph(s["point"], BODY),
                 Paragraph("IF ASKED", H2)]
        for q, a in s["qa"]:
            block.append(Paragraph(f"<b>{q}</b> {a}", BODY))
        if s["hand"]:
            block.append(Paragraph("HANDOVER", H2))
            block.append(Paragraph(f"<i>“{s['hand']}”</i>", BODY))
        else:
            block.append(Paragraph("END OF DECK", H2))
            block.append(Paragraph(
                "<i>Invite questions by block, then stop. Do not add a summary "
                "slide after this one.</i>", BODY))

        story.append(KeepTogether(block) if len(block) < 12 else block[0])
        if len(block) >= 12:
            story.extend(block[1:])
        story.append(PageBreak())

    # ── timing + rehearsal page ──────────────────────────────────────────
    story.append(Paragraph("TIMING PLAN", H1))
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph(
        "This plan assumes a 20-minute slot. Rehearse to 18 minutes so there "
        "is slack for a slow handover or a projector change.", BODY))
    story.append(Spacer(1, 3 * mm))
    rows = [["Presenter", "Slides", "Scripted", "Notes"],
            [PAWAN, "3, 4, 5", "4 min 00 s", "Opens. The footpath story sets the tone — do not rush it."],
            [MAZIN, "6 – 12", "9 min 30 s", "Longest block. Slide 08 is the pivot; slow down there."],
            [PAWAN, "13 – 16", "4 min 35 s", "Returning speaker — acknowledge it, then continue."],
            [AYUSH, "17 – 19", "3 min 15 s", "Let the screenshots speak; do not describe the UI."],
            [CHAITANYA, "20 – 22, 24", "4 min 30 s", "Evaluation honesty is the theme of this block."],
            [PAWAN, "23", "55 s", "Deployment, then hand back."],
            [ALL, "25", "30 s", "One line, then questions."],
            ["TOTAL", "25 slides", "≈ 19 min 25 s", "Leaves ~35 s buffer in a 20-minute slot."]]
    t = Table(rows, colWidths=[32 * mm, 24 * mm, 26 * mm, 88 * mm])
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "Serif"),
        ("FONTNAME", (0, 0), (-1, 0), "Serif-B"),
        ("FONTNAME", (0, -1), (-1, -1), "Serif-B"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("TEXTCOLOR", (0, 0), (-1, -1), INK),
        ("BACKGROUND", (0, 0), (-1, 0), MID),
        ("BACKGROUND", (0, -1), (-1, -1), LIGHT),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#808080")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
    ]))
    story += [t, Spacer(1, 10 * mm)]

    story.append(Paragraph("REHEARSAL CHECKLIST", H2))
    for line in [
        "Run the deck once end-to-end with a timer before the review. The two "
        "risks are Mazin's block running long and the handovers being improvised.",
        "Each presenter rehearses only their own block, then the team runs the "
        "five handover sentences alone, twice.",
        "Decide who answers each class of question now — the routing is on "
        "slide 25 and on the last page of this guide.",
        "Have the running application open in a second window. If a question "
        "asks to see it, show it live; the screenshots are the fallback.",
        "Know the three numbers without notes: 73.6 overall, 85.3 on the "
        "86.2 percent accepted, 13.8 abstained. And 0.934 for duplicates.",
        "The one number to say carefully is the drainage F1 of zero. Say it "
        "before anyone asks.",
    ]:
        story.append(Paragraph(f"▪&nbsp;&nbsp;{line}", BODY))

    story.append(Spacer(1, 8 * mm))
    story.append(Paragraph("QUESTION ROUTING", H2))
    rows = [["If the question is about…", "It goes to"],
            ["The problem, requirements, backend, lifecycle, tests, deployment", PAWAN],
            ["Classification, prompts, calibration, duplicates, priority, metrics, the negative result", MAZIN],
            ["Any screen, the design system, responsiveness, real-time behaviour", AYUSH],
            ["Categories, routing, corpora, disjointness, diagrams, documentation, future work", CHAITANYA]]
    t = Table(rows, colWidths=[120 * mm, 50 * mm])
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "Serif"),
        ("FONTNAME", (0, 0), (-1, 0), "Serif-B"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("TEXTCOLOR", (0, 0), (-1, -1), INK),
        ("BACKGROUND", (0, 0), (-1, 0), MID),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#808080")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(t)

    doc.build(story)
    print(f"✓ wrote {OUT}")
    return OUT


if __name__ == "__main__":
    build()
