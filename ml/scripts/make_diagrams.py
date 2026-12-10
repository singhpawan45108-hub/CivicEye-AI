"""
Generate UML / software-engineering diagrams for the project report.
Vector-quality PNGs at 300 dpi, IEEE-print friendly.

  fig_usecase.png   – use-case diagram (3 actors)
  fig_erd.png       – entity–relationship diagram
  fig_dfd_l0.png    – level-0 context diagram
  fig_dfd_l1.png    – level-1 data-flow diagram
  fig_sequence.png  – sequence diagram for complaint submission
  fig_class.png     – domain class diagram
  fig_state.png     – complaint state machine
  fig_gantt.png     – project schedule (Gantt)
"""
from __future__ import annotations
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Ellipse, Circle

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "deliverables" / "diagrams"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "savefig.dpi": 300})

INK = "#1e293b"; LINE = "#64748b"; ACCENT = "#4f46e5"; TEAL = "#0d9488"
AMBER = "#d97706"; ROSE = "#e11d48"; SLATE = "#475569"


def save(fig, name):
    fig.savefig(OUT / name, bbox_inches="tight", facecolor="white", pad_inches=0.15)
    plt.close(fig)
    print("  →", name)


def rbox(ax, x, y, w, h, fc="#eef2ff", ec=ACCENT, lw=1.1, r=0.02, z=2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.006,rounding_size={r}",
                                fc=fc, ec=ec, lw=lw, zorder=z))


def label(ax, x, y, s, size=8, weight="normal", color=INK, ha="center", va="center", rot=0, **kw):
    ax.text(x, y, s, fontsize=size, weight=weight, color=color, ha=ha, va=va,
            rotation=rot, zorder=6, **kw)


def arrow(ax, p1, p2, color=LINE, lw=1.0, style="-|>", ls="-", ms=10, conn=None, z=3):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle=style, color=color, lw=lw, linestyle=ls,
                                 mutation_scale=ms, zorder=z, shrinkA=2, shrinkB=2,
                                 connectionstyle=conn or "arc3,rad=0"))


# ────────────────────────────── use case ───────────────────────────────────
def usecase():
    fig, ax = plt.subplots(figsize=(9.8, 6.1))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    # system boundary
    rbox(ax, 0.235, 0.075, 0.53, 0.855, fc="#f8fafc", ec="#94a3b8", lw=1.4, r=0.012)
    label(ax, 0.50, 0.900, "CivicEye AI Platform", 10.5, "bold", SLATE)

    def actor(x, y, name, col, flip=False):
        ax.add_patch(Circle((x, y + 0.052), 0.019, fc="white", ec=col, lw=1.6, zorder=4))
        ax.plot([x, x], [y + 0.033, y - 0.002], color=col, lw=1.6, zorder=4)
        ax.plot([x - 0.026, x + 0.026], [y + 0.019, y + 0.019], color=col, lw=1.6, zorder=4)
        ax.plot([x, x - 0.020], [y - 0.002, y - 0.033], color=col, lw=1.6, zorder=4)
        ax.plot([x, x + 0.020], [y - 0.002, y - 0.033], color=col, lw=1.6, zorder=4)
        label(ax, x, y - 0.055, name, 9.4, "bold", col)

    actor(0.085, 0.60, "Citizen", ACCENT)
    actor(0.895, 0.60, "Officer", TEAL)
    actor(0.50, -0.055, "Administrator", ROSE) if False else None

    cases = [
        (0.335, 0.815, "Register / login", ACCENT),
        (0.665, 0.815, "Submit civic complaint", ACCENT),
        (0.335, 0.700, "Track complaint status", ACCENT),
        (0.665, 0.700, "Rate resolution / reopen", ACCENT),
        (0.335, 0.585, "View city map & insights", ACCENT),
        (0.665, 0.585, "AI triage  «include»", "#7c3aed"),
        (0.335, 0.470, "Manage department queue", TEAL),
        (0.665, 0.470, "Transition complaint status", TEAL),
        (0.335, 0.355, "Confirm / merge duplicates", TEAL),
        (0.665, 0.355, "View governance analytics", ROSE),
        (0.335, 0.240, "Manage users & audit", ROSE),
        (0.665, 0.240, "Configure AI thresholds / SLA", ROSE),
    ]
    for cx, cy, txt, col in cases:
        ax.add_patch(Ellipse((cx, cy), 0.27, 0.078, fc="white", ec="#cbd5e1", lw=1.0, zorder=3))
        label(ax, cx, cy, txt, 6.7)

    # citizen links
    for cy in [0.815, 0.757, 0.700, 0.643, 0.585]:
        ax.plot([0.108, 0.200], [0.62, cy], color=ACCENT, lw=0.75, zorder=1, alpha=0.85)
    # officer links
    for cy in [0.470, 0.415, 0.355]:
        ax.plot([0.872, 0.800], [0.62, cy], color=TEAL, lw=0.75, zorder=1, alpha=0.85)
    # admin links (from a boundary-mounted admin actor at bottom)
    actor(0.50, 0.028, "Administrator", ROSE)
    for cx in [0.335, 0.665]:
        ax.plot([0.50, cx], [0.062, 0.200], color=ROSE, lw=0.75, zorder=1, alpha=0.85)
    # include arrow: submit → AI triage (drawn in the gutter between columns)
    arrow(ax, (0.800, 0.790), (0.800, 0.610), color="#a78bfa", lw=0.9, ls="--", ms=8,
          conn="arc3,rad=-0.35")
    label(ax, 0.858, 0.700, "«include»", 5.6, color="#a78bfa", ha="left")

    ax.set_title("Use-case diagram — CivicEye AI", fontsize=11.5, weight="bold", color=INK)
    save(fig, "fig_usecase.png")


# ────────────────────────────────── ERD ────────────────────────────────────
def erd():
    fig, ax = plt.subplots(figsize=(10.2, 6.4))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    def ent(x, y, w, title, rows, ec=ACCENT, fc="#eef2ff"):
        h = 0.052 + 0.0365 * len(rows)
        rbox(ax, x, y - h, w, h, fc="#fff", ec=ec, lw=1.2, r=0.014)
        ax.add_patch(FancyBboxPatch((x, y - 0.052), w, 0.052, boxstyle="round,pad=0.0,rounding_size=0.014",
                                    fc=fc, ec=ec, lw=1.2, zorder=3))
        label(ax, x + w / 2, y - 0.026, title, 8.4, "bold", ec)
        for i, r in enumerate(rows):
            label(ax, x + 0.014, y - 0.052 - 0.0183 - i * 0.0365, r, 6.5, color=INK, ha="left")
        return (x, y, w, h)

    ent(0.03, 0.95, 0.235, "users",
        ["PK id", "name, email  UQ", "password_hash (bcrypt)", "role: citizen|officer|admin",
         "department, ward, phone", "created_at"], ACCENT)
    ent(0.395, 0.95, 0.245, "complaints",
        ["PK id", "FK citizen_id → users", "display_id  UQ (CMP-YYYY-XXX)",
         "category_key, department", "confidence, ai_tier", "priority_score, priority_level",
         "lat, lng, ward, address", "image_url, phash", "embedding (512-d)",
         "status, is_duplicate, duplicate_of", "FK assigned_officer → users",
         "sla_due_at, resolved_at", "created_at, updated_at"], TEAL)
    ent(0.755, 0.95, 0.215, "status_history",
        ["PK id", "FK complaint_id → complaints", "from_status, to_status",
         "remark", "FK actor_id → users", "created_at"], AMBER)
    ent(0.03, 0.40, 0.235, "notifications",
        ["PK id", "FK user_id → users", "type, title, body", "meta (JSON)", "read", "created_at"], "#7c3aed")
    ent(0.395, 0.36, 0.245, "feedback",
        ["PK id", "FK complaint_id → complaints", "FK user_id → users",
         "rating (1–5)", "comment", "created_at"], "#0891b2")
    ent(0.755, 0.40, 0.215, "audit_log",
        ["PK id", "FK actor_id → users", "action, entity", "before / after (JSON)",
         "created_at"], ROSE)

    # relationships — anchored on the actual entity boxes
    def edge_lr(x1, x2, y, lab):
        arrow(ax, (x1, y), (x2, y), color=SLATE, style="-", lw=1.1)
        label(ax, (x1 + x2) / 2, y + 0.016, lab, 6.4, color=SLATE)

    edge_lr(0.265, 0.395, 0.836, "1 : N")          # users  → complaints
    edge_lr(0.640, 0.755, 0.800, "1 : N")          # complaints → status_history
    edge_lr(0.640, 0.755, 0.470, "N : 1")          # feedback → complaints
    edge_lr(0.265, 0.395, 0.236, "1 : N")          # notifications → feedback (via users)
    ax.plot([0.1475, 0.1475], [0.602, 0.462], color=SLATE, lw=1.1, ls="--", zorder=1)
    label(ax, 0.157, 0.535, "1 : N", 6.4, color=SLATE, ha="left")
    ax.plot([0.8625, 0.8625], [0.688, 0.462], color=SLATE, lw=1.1, ls="--", zorder=1)
    label(ax, 0.872, 0.575, "1 : N", 6.4, color=SLATE, ha="left")

    ax.set_title("Entity–relationship diagram (PostgreSQL profile; the demonstrator mirrors this schema)",
                 fontsize=10.6, weight="bold", color=INK)
    save(fig, "fig_erd.png")


# ─────────────────────────────── DFD level-0 ───────────────────────────────
def dfd0():
    fig, ax = plt.subplots(figsize=(8.2, 4.0))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    def ext(x, y, w, h, s, fc="#f1f5f9"):
        rbox(ax, x, y, w, h, fc=fc, ec=SLATE, lw=1.2, r=0.008)
        label(ax, x + w / 2, y + h / 2, s, 7.6, "bold")

    def proc(x, y, w, h, s):
        ax.add_patch(Circle((x + w / 2, y + h / 2), min(w, h) / 2, fc="#eef2ff", ec=ACCENT, lw=1.3, zorder=3))
        label(ax, x + w / 2, y + h / 2, s, 6.8, "bold", ACCENT)

    ext(0.01, 0.40, 0.16, 0.17, "Citizen")
    ext(0.83, 0.40, 0.16, 0.17, "Officer /\nAdministrator")
    ext(0.40, 0.01, 0.20, 0.13, "Pune Municipal\nCorporation")
    proc(0.385, 0.40, 0.23, 0.23, "0\nCivicEye AI\nPlatform")

    arrow(ax, (0.17, 0.52), (0.385, 0.52), lw=1.2)
    label(ax, 0.277, 0.545, "photo + GPS + text", 6.2, color=SLATE)
    arrow(ax, (0.385, 0.44), (0.17, 0.44), lw=1.2, ls="--")
    label(ax, 0.277, 0.415, "AI verdict, status, SLA", 6.2, color=SLATE)
    arrow(ax, (0.615, 0.52), (0.83, 0.52), lw=1.2, ls="--")
    label(ax, 0.722, 0.545, "prioritised queue", 6.2, color=SLATE)
    arrow(ax, (0.83, 0.44), (0.615, 0.44), lw=1.2)
    label(ax, 0.722, 0.415, "status transitions", 6.2, color=SLATE)
    arrow(ax, (0.50, 0.40), (0.50, 0.14), lw=1.2, ls="--")
    label(ax, 0.515, 0.27, "KPIs, SLA reports", 6.2, color=SLATE, ha="left")

    ax.set_title("Data-flow diagram — Level 0 (context)", fontsize=10.6, weight="bold", color=INK)
    save(fig, "fig_dfd_l0.png")


# ─────────────────────────────── DFD level-1 ───────────────────────────────
def dfd1():
    fig, ax = plt.subplots(figsize=(10.4, 5.2))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    def proc(x, y, w, h, num, name, ec=ACCENT, fc="#eef2ff"):
        rbox(ax, x, y, w, h, fc=fc, ec=ec, lw=1.2, r=0.018)
        ax.plot([x, x + w], [y + h - 0.035, y + h - 0.035], color=ec, lw=0.9)
        label(ax, x + w / 2, y + h - 0.018, f"{num}. {name}", 7.0, "bold", ec)
        return (x, y, w, h)

    def store(x, y, w, s):
        ax.plot([x, x + w], [y, y], color=TEAL, lw=1.4)
        ax.plot([x, x + w], [y - 0.055, y - 0.055], color=TEAL, lw=1.4)
        ax.plot([x, x], [y, y - 0.055], color=TEAL, lw=1.4)
        ax.plot([x + w, x + w], [y, y - 0.055], color=TEAL, lw=1.4)
        label(ax, x + w / 2, y - 0.0275, s, 6.6, "bold", TEAL)

    proc(0.02, 0.66, 0.17, 0.22, "1", "Authentication", SLATE, "#f8fafc")
    proc(0.02, 0.30, 0.17, 0.22, "2", "Complaint Intake")
    proc(0.245, 0.30, 0.17, 0.22, "3", "AI Triage Engine", "#7c3aed", "#faf5ff")
    proc(0.47, 0.66, 0.17, 0.22, "4", "Routing & Priority", AMBER, "#fffbeb")
    proc(0.695, 0.66, 0.17, 0.22, "5", "Lifecycle Mgmt", TEAL, "#f0fdfa")
    proc(0.695, 0.30, 0.17, 0.22, "6", "Notification Hub", "#0891b2", "#ecfeff")
    proc(0.47, 0.30, 0.17, 0.22, "7", "Analytics", ROSE, "#fff1f2")

    store(0.30, 0.10, 0.16, "D1  users")
    store(0.50, 0.10, 0.16, "D2  complaints")
    store(0.70, 0.10, 0.16, "D3  status_history")
    store(0.13, 0.10, 0.14, "D4  audit_log")

    arrow(ax, (0.10, 0.66), (0.10, 0.52), ls="--", color=SLATE)
    arrow(ax, (0.19, 0.41), (0.245, 0.41), lw=1.1)
    arrow(ax, (0.415, 0.41), (0.47, 0.41), lw=1.1)
    arrow(ax, (0.33, 0.30), (0.33, 0.16), lw=1.0, ls="--", color=TEAL)
    arrow(ax, (0.38, 0.52), (0.50, 0.66), lw=1.0, color="#94a3b8")
    arrow(ax, (0.55, 0.52), (0.50, 0.66), lw=0, color="#94a3b8", style="-")
    arrow(ax, (0.64, 0.77), (0.695, 0.77), lw=1.1)
    arrow(ax, (0.695, 0.72), (0.64, 0.72), lw=1.0, ls="--", color=TEAL)
    arrow(ax, (0.78, 0.66), (0.78, 0.52), lw=1.0, ls="--", color=TEAL)
    arrow(ax, (0.58, 0.10), (0.78, 0.30), lw=1.0, ls="--", color=TEAL, conn="arc3,rad=-0.25")
    arrow(ax, (0.555, 0.30), (0.60, 0.14), lw=0, color=TEAL, style="-")
    arrow(ax, (0.47, 0.34), (0.30, 0.16), lw=1.0, ls="--", color=TEAL)
    arrow(ax, (0.245, 0.36), (0.24, 0.16), lw=1.0, ls="--", color=TEAL)

    ax.set_title("Data-flow diagram — Level 1 (functional decomposition)", fontsize=10.8, weight="bold", color=INK)
    save(fig, "fig_dfd_l1.png")


# ───────────────────────────── sequence diagram ────────────────────────────
def sequence():
    fig, ax = plt.subplots(figsize=(10.4, 6.2))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    actors = [("Citizen\nSPA", 0.05, ACCENT), ("API\nGateway", 0.235, SLATE),
              ("AI Engine\n(FastAPI)", 0.425, "#7c3aed"), ("PostgreSQL\n/storage", 0.615, TEAL),
              ("Socket.IO\nrooms", 0.79, AMBER), ("Officer\nconsole", 0.945, "#0891b2")]
    for name, x, col in actors:
        rbox(ax, x - 0.058, 0.905, 0.116, 0.075, fc="white", ec=col, lw=1.3, r=0.012)
        label(ax, x, 0.9425, name, 6.8, "bold", col)
        ax.plot([x, x], [0.905, 0.03], color="#cbd5e1", lw=0.9, ls=(0, (4, 3)), zorder=1)

    steps = [
        (0.05, 0.235, "POST /api/complaints (multipart)", 0.855, SOLID := "-"),
        (0.235, 0.235, "validate JWT · RBAC · 8 MB · MIME", 0.815, "-"),
        (0.235, 0.615, "fetch open candidates ≤ 3 km", 0.775, "-"),
        (0.615, 0.235, "candidate set {emb, phash, lat, lng}", 0.735, "--"),
        (0.235, 0.425, "POST /v1/analyze {image, coords, candidates}", 0.695, "-"),
        (0.425, 0.425, "CLIP forward pass → 512-d embedding", 0.655, "-"),
        (0.425, 0.425, "① classify ② dedup ③ priority", 0.615, "-"),
        (0.425, 0.235, "verdict + scores + latency", 0.575, "--"),
        (0.235, 0.615, "INSERT complaint + status_history", 0.535, "-"),
        (0.235, 0.79, "emit new_complaint → dept room", 0.495, "-"),
        (0.235, 0.05, "201 {complaint, ai explanation}", 0.455, "--"),
        (0.79, 0.945, "push notification", 0.415, "--"),
        (0.945, 0.235, "PATCH /complaints/:id/status", 0.36, "-"),
        (0.235, 0.235, "validate transition legality", 0.32, "-"),
        (0.235, 0.615, "UPDATE + INSERT status_history", 0.28, "-"),
        (0.235, 0.79, "emit status_update", 0.24, "-"),
        (0.79, 0.05, "push status_update (no reload)", 0.20, "--"),
        (0.235, 0.945, "200 {updated complaint}", 0.16, "--"),
    ]
    for x1, x2, msg, y, ls in steps:
        if x1 == x2:
            ax.add_patch(FancyBboxPatch((x1 - 0.05, y - 0.013), 0.10, 0.026,
                                        boxstyle="round,pad=0.002,rounding_size=0.006",
                                        fc="#f1f5f9", ec="#e2e8f0", lw=0.6, zorder=3))
            label(ax, x1, y, msg, 5.4, color="#475569")
        else:
            arrow(ax, (x1, y), (x2, y), lw=1.0, ls=ls, ms=8)
            mx = (x1 + x2) / 2
            label(ax, mx, y + 0.016, msg, 5.5, color=INK,
                  bbox=dict(fc="white", ec="none", pad=0.8))

    for x, (a, b, lbl) in [(0.235, (0.855, 0.455, "auth + intake")),
                           (0.425, (0.695, 0.575, "«ai»")),
                           (0.235, (0.36, 0.16, "«lifecycle»"))]:
        pass
    ax.plot([0.235, 0.235], [0.87, 0.85], color=ACCENT, lw=6, alpha=0.28)
    ax.plot([0.235, 0.235], [0.375, 0.155], color=ACCENT, lw=6, alpha=0.28)
    ax.plot([0.425, 0.425], [0.71, 0.57], color="#7c3aed", lw=6, alpha=0.28)
    ax.text(0.02, 0.51, "Phase 1\nauthentication\n& intake", fontsize=6.2, color=ACCENT, va="center")
    ax.text(0.335, 0.64, "Phase 2\nAI triage", fontsize=6.2, color="#7c3aed", va="center", ha="right")
    ax.text(0.02, 0.265, "Phase 3\nlifecycle\n& fan-out", fontsize=6.2, color=TEAL, va="center")

    ax.set_title("Sequence diagram — complaint submission and status propagation",
                 fontsize=10.6, weight="bold", color=INK)
    save(fig, "fig_sequence.png")


# ──────────────────────────── class diagram ────────────────────────────────
def classdiagram():
    fig, ax = plt.subplots(figsize=(10.0, 6.0))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    def cls(x, y, w, name, attrs, methods, ec=ACCENT, fc="#eef2ff"):
        ah = 0.027 * len(attrs); mh = 0.027 * len(methods)
        h = 0.045 + ah + mh + 0.008
        rbox(ax, x, y - h, w, h, fc="#fff", ec=ec, lw=1.15, r=0.014)
        ax.add_patch(FancyBboxPatch((x, y - 0.042), w, 0.042, boxstyle="round,pad=0,rounding_size=0.014",
                                    fc=fc, ec=ec, lw=1.15, zorder=3))
        label(ax, x + w / 2, y - 0.021, name, 7.4, "bold", ec)
        yy = y - 0.055
        for a in attrs:
            label(ax, x + 0.008, yy, a, 5.7, color=INK, ha="left"); yy -= 0.027
        ax.plot([x, x + w], [yy + 0.008, yy + 0.008], color=ec, lw=0.6, ls=":")
        yy -= 0.009
        for m in methods:
            label(ax, x + 0.008, yy, m, 5.7, color="#475569", ha="left"); yy -= 0.027
        return (x, y - h / 2, w, h)

    cls(0.02, 0.95, 0.27, "User",
        ["- id: UUID", "- email: string  «unique»", "- passwordHash: string", "- role: Role", "- department?: string"],
        ["+ login(pw): Token", "+ canTransition(c): bool"], SLATE, "#f8fafc")
    cls(0.37, 0.95, 0.30, "Complaint",
        ["- id: UUID", "- displayId: string  «unique»", "- category: Category", "- confidence: float", "- priority: Priority", "- location: GeoPoint", "- status: Status", "- embedding: float[512]", "- phash: uint64"],
        ["+ classify(): Category", "+ assess(): AiVerdict", "+ transitionTo(s): void"], ACCENT)
    cls(0.72, 0.95, 0.26, "StatusEvent",
        ["- id: UUID", "- from: Status?", "- to: Status", "- remark: string", "- actor: User", "- at: DateTime"], ["+ render(): TimelineRow"], AMBER, "#fffbeb")

    cls(0.02, 0.44, 0.27, "AiEngine «service»",
        ["- classifier: CLIP", "- deduplicator: Dedup", "- priority: Model"],
        ["+ analyze(img,geo,cand): Verdict"], "#7c3aed", "#faf5ff")
    cls(0.37, 0.47, 0.30, "AiVerdict «value object»",
        ["+ category: Category", "+ confidence: float", "+ ranking: Category[3]", "+ duplicate: DupResult", "+ priority: PriorityResult", "+ latencyMs: int"],
        ["+ needsReview(): bool"], "#4f46e5", "#eef2ff")
    cls(0.72, 0.46, 0.26, "PriorityResult",
        ["+ base: int", "+ confidenceBonus: float", "+ densityBonus: int", "+ duplicateBonus: int", "+ score: float", "+ level: Priority", "+ slaHours: int"],
        ["+ explain(): string"], TEAL, "#f0fdfa")

    cls(0.02, 0.13, 0.27, "Deduplicator",
        ["- wVisual = 0.55", "- wPhash = 0.15", "- wGeo = 0.30"],
        ["+ score(a,b): DupScore", "+ find(cand): DupResult"], AMBER, "#fffbeb")
    cls(0.37, 0.13, 0.30, "DepartmentRouter",
        ["- map: Map<Category,Dept>"],
        ["+ route(c): Department  O(1)"], SLATE, "#f8fafc")
    cls(0.72, 0.13, 0.26, "NotificationHub",
        ["- rooms: Map<string,Set>"],
        ["+ emit(event, payload)", "+ notify(user, msg)"], "#0891b2", "#ecfeff")

    # relations
    arrow(ax, (0.29, 0.84), (0.37, 0.84), color=SLATE, style="-|>", lw=1.0, ms=9)
    label(ax, 0.33, 0.858, "1 owns *", 5.8, color=SLATE)
    arrow(ax, (0.67, 0.84), (0.72, 0.84), color=SLATE, style="-|>", lw=1.0, ms=9)
    label(ax, 0.695, 0.858, "1 history *", 5.8, color=SLATE)
    arrow(ax, (0.52, 0.72), (0.52, 0.62), color="#7c3aed", style="-|>", lw=1.0, ls="--", ms=9)
    label(ax, 0.545, 0.67, "produces", 5.8, color="#7c3aed", ha="left")
    arrow(ax, (0.67, 0.55), (0.72, 0.55), color=TEAL, style="-|>", lw=1.0, ms=9)
    label(ax, 0.695, 0.568, "has", 5.8, color=TEAL)
    arrow(ax, (0.185, 0.44), (0.185, 0.30), color="#7c3aed", style="-", lw=1.0, ls=":")
    arrow(ax, (0.155, 0.255), (0.32, 0.44), color="#7c3aed", style="-", lw=1.0, ls=":", conn="arc3,rad=0.2")
    arrow(ax, (0.29, 0.255), (0.37, 0.40), color=SLATE, style="-|>", lw=1.0, ls="--", ms=9, conn="arc3,rad=-0.15")
    label(ax, 0.30, 0.335, "routes", 5.8, color=SLATE, ha="left")
    arrow(ax, (0.67, 0.40), (0.72, 0.26), color="#0891b2", style="-|>", lw=1.0, ls="--", ms=9)
    label(ax, 0.705, 0.335, "publishes", 5.8, color="#0891b2", ha="left")

    ax.set_title("Domain class diagram", fontsize=10.8, weight="bold", color=INK)
    save(fig, "fig_class.png")


# ─────────────────────────── state machine ─────────────────────────────────
def state():
    fig, ax = plt.subplots(figsize=(9.4, 4.0))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    states = [("Open", 0.115, 0.50), ("Assigned", 0.325, 0.50), ("In Progress", 0.545, 0.50),
              ("Resolved", 0.755, 0.50), ("Closed", 0.905, 0.50)]
    for name, x, y in states:
        ax.add_patch(FancyBboxPatch((x - 0.072, y - 0.075), 0.144, 0.15,
                                    boxstyle="round,pad=0.006,rounding_size=0.028",
                                    fc="white", ec=ACCENT if name != "Closed" else SLATE, lw=1.5, zorder=3))
        label(ax, x, y, name, 8.6, "bold", ACCENT if name != "Closed" else SLATE)

    ax.add_patch(Circle((0.028, 0.50), 0.017, fc=INK, ec=INK, zorder=4))
    arrow(ax, (0.045, 0.50), (0.043, 0.50), lw=1.2, ms=10)
    arrow(ax, (0.045, 0.50), (0.115 - 0.075, 0.50), lw=1.2, ms=10)
    ax.add_patch(Circle((0.958, 0.50), 0.019, fc="white", ec=INK, lw=1.4, zorder=4))
    ax.add_patch(Circle((0.958, 0.50), 0.012, fc=INK, ec=INK, zorder=5))
    arrow(ax, (0.905 + 0.075, 0.50), (0.938, 0.50), lw=1.2, ms=10)

    def t(x1, x2, lab):
        arrow(ax, (x1, 0.50), (x2, 0.50), lw=1.1, ms=9)
        label(ax, (x1 + x2) / 2, 0.545, lab, 6.2, color="#475569")

    t(0.115 + 0.072, 0.325 - 0.072, "assign(officer)")
    t(0.325 + 0.072, 0.545 - 0.072, "start work")
    t(0.545 + 0.072, 0.755 - 0.072, "resolve")
    t(0.755 + 0.072, 0.905 - 0.072, "citizen confirms")

    # back edges
    arrow(ax, (0.325, 0.425), (0.115, 0.425), lw=1.0, ls="--", ms=9, conn="arc3,rad=0.35")
    label(ax, 0.22, 0.325, "unassign / reassign", 6.0, color=AMBER)
    arrow(ax, (0.545, 0.425), (0.325, 0.425), lw=1.0, ls="--", ms=9, conn="arc3,rad=0.3")
    label(ax, 0.435, 0.345, "send back", 6.0, color=AMBER)
    arrow(ax, (0.755, 0.575), (0.545, 0.575), lw=1.0, ls="--", ms=9, conn="arc3,rad=-0.3")
    label(ax, 0.65, 0.655, "citizen disputes (≤ 7 d)", 6.0, color=ROSE)
    arrow(ax, (0.755, 0.425), (0.755, 0.30), lw=1.0, ls=":", ms=0, style="-")
    ax.add_patch(FancyBboxPatch((0.79, 0.22), 0.19, 0.13, boxstyle="round,pad=0.006,rounding_size=0.012",
                                fc="#fffbeb", ec=AMBER, lw=1.0, zorder=3))
    label(ax, 0.885, 0.285, "SLA clock pauses\non Resolved", 5.8, color=AMBER)

    ax.set_title("Complaint lifecycle — validated state machine (server-enforced)",
                 fontsize=10.6, weight="bold", color=INK)
    save(fig, "fig_state.png")


# ───────────────────────────── gantt chart ─────────────────────────────────
def gantt():
    import numpy as np
    fig, ax = plt.subplots(figsize=(9.6, 4.4))
    tasks = [
        ("Group formation & topic registration", 0, 2, SLATE),
        ("Guide allocation, title finalisation", 1, 2, SLATE),
        ("Literature survey & gap analysis", 2, 5, ACCENT),
        ("Requirement specification (SRS)", 4, 3, ACCENT),
        ("Dataset collection & taxonomy definition", 5, 4, "#7c3aed"),
        ("System & UI design (UML, ER, DFD)", 6, 3, ACCENT),
        ("Mid-term review & presentation", 7, 1, ROSE),
        ("Backend: auth, complaints, lifecycle", 8, 4, TEAL),
        ("AI engine: CLIP, dedup, priority", 9, 4, "#7c3aed"),
        ("Frontend: citizen / officer / admin", 10, 4, AMBER),
        ("Integration, Socket.IO, analytics", 12, 3, TEAL),
        ("Evaluation harness & ablations", 13, 3, "#7c3aed"),
        ("Testing: unit, API, E2E, load", 15, 2, AMBER),
        ("Docker, deployment & hardening", 16, 2, SLATE),
        ("Research paper drafting", 15, 3, ACCENT),
        ("Final report & end-term presentation", 17, 2, ROSE),
    ]
    for i, (name, start, dur, col) in enumerate(tasks):
        y = len(tasks) - i
        ax.barh(y, dur, left=start, height=0.55, color=col, alpha=0.88, edgecolor="white", lw=0.8)
        ax.text(start + dur + 0.15, y, name, va="center", fontsize=7.2, color=INK)
    ax.set_yticks([])
    ax.set_xlim(0, 19)
    ax.set_xticks(range(0, 20, 2))
    ax.set_xlabel("Month of the academic year (Jul 2026 → May 2027)", fontsize=8.4)
    ax.grid(axis="x", color="#e2e8f0", lw=0.7)
    ax.set_axisbelow(True)
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.axvline(7.5, color=ROSE, ls="--", lw=1.0, alpha=0.6)
    ax.text(7.6, len(tasks) + 0.4, "mid-term", fontsize=6.6, color=ROSE)
    ax.set_title("Capstone project schedule (Gantt)", fontsize=10.6, weight="bold", color=INK, loc="left")
    fig.tight_layout()
    save(fig, "fig_gantt.png")


if __name__ == "__main__":
    print("Generating UML / design diagrams →", OUT)
    for fn in [usecase, erd, dfd0, dfd1, sequence, classdiagram, state, gantt]:
        try:
            fn()
        except Exception as e:
            print("  ✗", fn.__name__, "->", e)
    print("done")
