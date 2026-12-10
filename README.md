# CivicEye AI

> An AI-powered smart civic issue detection and management system.
> One photograph + one GPS fix → a routed, prioritised, auditable work order.

**B.Tech CSE Capstone Project** · Department of Computer Engineering and Technology
Dr. Vishwanath Karad MIT World Peace University, Pune · 2026 – 2027
Mazin Ansari · Pawan Kumar Singh · Ayush Mahajan · Chaitanya Purkar
Guide: **Dr. Vitthal Sadashiv Gutte**

---

## What it does

A citizen photographs a civic defect. The platform, with no manual categorisation:

1. **Classifies** it into one of six categories using zero-shot CLIP ViT-B/32 — no task-specific training data — executed on CPU through ONNX Runtime.
2. **Detects duplicates** against open complaints within 3 km using three fused signals: CLIP embedding cosine similarity, a 64-bit DCT perceptual hash, and Haversine distance.
3. **Scores priority** with a transparent additive model and assigns a department and an SLA target.
4. **Routes the complaint to that department itself** — the ticket is created as `Assigned`,
   already in the department's officer queue, with no administrator in between.
5. **Notifies** the citizen and the department in real time over Socket.IO, and records every transition in an immutable audit trail.

When the classifier is not confident, it **abstains** rather than guessing. The abstention is
also a routing rule: rather than dropping the ticket in an admin queue, the citizen is asked
to confirm the category, and that single answer assigns it. See
[`docs/AUTO_ASSIGNMENT.md`](docs/AUTO_ASSIGNMENT.md).

### Automatic routing

| Photo shows | Category | Department |
|---|---|---|
| Pothole, road damage | `pothole` | Road & Infrastructure |
| Garbage, dumped waste | `garbage` | Road & Infrastructure |
| Footpath encroachment | `footpath` | Road & Infrastructure |
| Broken streetlight | `streetlight` | Electrical & Streetlight |
| Water leakage | `water_leak` | Water Supply |
| Blocked drainage | `drainage` | Drainage |

The admin console is **monitoring only**: routing table, auto-assign rate, department queues,
live feed. It has no assign or dispatch control.

### Measured performance

| Metric | Value |
|---|---|
| Top-1 accuracy (held-out, n = 87) | **73.6 %** |
| Accuracy on auto-accepted queries | **85.3 %** at **86.2 %** coverage (13.8 % review) |
| Macro-F1 | **0.7348** |
| Duplicate detection F1 | **0.934** (precision 0.992, recall 0.882, 224 pairs) |
| End-to-end latency (CPU) | **p50 166 ms** · p95 220 ms · p99 242 ms |
| Prompt-engineering gain (test macro-F1) | **+0.239** (0.464 → 0.703), zero training |
| Priority invariants | **168 / 168** pass |
| Test suite | **29 pass · 1 skip · 0 fail** |

All numbers regenerate from `ml/scripts/evaluate.py`; see [`experiments/`](experiments/).

---

## Architecture

```
┌──────────────────┐   REST + Socket.IO    ┌──────────────────┐   HTTP    ┌──────────────────┐
│   React 18 SPA   │ ────────────────────► │  Express 5 API   │ ────────► │  FastAPI AI tier │
│ citizen · officer│ ◄──────────────────── │  domain services │ ◄──────── │  CLIP ViT-B/32   │
│ · administrator  │      live events      │  store adapter   │  verdict  │  ONNX Runtime    │
└──────────────────┘                       └──────────────────┘           └──────────────────┘
                                                    │
                                       JSON snapshot  /  PostgreSQL + Redis
```

- **Presentation** — three role-scoped experiences, no business rules.
- **Application** — Express service layer; lifecycle, routing, priority and SLA are unit-testable without HTTP.
- **Intelligence** — separate process, so it can be replaced, restarted, or degraded to a heuristic tier (L2) when unavailable.
- **Consistency is structural** — one CLIP forward pass produces the embedding that both classification and deduplication consume.

---

## Quick start

### Prerequisites
- Node.js ≥ 18
- Python 3.10+ with `onnxruntime`, `numpy`, `Pillow`, `fastapi`, `uvicorn`
- ~600 MB of disk for the CLIP ONNX models (downloaded on first run)

### Run the demo

```bash
# 1. dependencies
npm install
pip install -r ai-engine/requirements.txt

# 2. bootstrap: seed → build corpus → embed → attach uploads
bash scripts/bootstrap_demo.sh

# 3. start everything (AI engine :8000, API :5000, client :5173)
npm run demo
```

Open <http://localhost:5173>.

### Demo logins

| Role | Email | Password | Sees |
|---|---|---|---|
| Citizen | `citizen@civiceye.in` | `citizen123` | own reports, live status |
| Officer · Roads | `road@civiceye.in` | `officer123` | pothole · garbage · footpath |
| Officer · Streetlight | `electrical@civiceye.in` | `officer123` | streetlight |
| Officer · Water | `water@civiceye.in` | `officer123` | water leak |
| Officer · Drainage | `drainage@civiceye.in` | `officer123` | drainage |
| Administrator | `admin@civiceye.in` | `admin123` | monitoring + analytics |

### Services

| Service | Port | Command |
|---|---|---|
| React client (Vite) | 5173 | `npm --prefix client run dev` |
| Express API + Socket.IO | 5000 | `npm --prefix server start` |
| AI engine (FastAPI) | 8000 | `uvicorn app.main:app --app-dir ai-engine --port 8000` |

Health checks: `GET :5000/api/health`, `GET :8000/v1/health`.

---

## Repository layout

```
CivicEye-AI/
├── client/              React 18 SPA (Vite) — 3 role experiences
├── server/              Express 5 API, domain services, store adapter
│   ├── src/services/    lifecycle · priority · dedup · analytics
│   ├── src/store/       JSON snapshot ⇄ PostgreSQL profile
│   └── tests/           core.test.js — 30 cases, zero extra deps
├── ai-engine/           FastAPI + CLIP ONNX
│   ├── app/classifier.py      prompt bank, confusable-pair gate
│   ├── app/dedup.py           three-signal fusion
│   ├── app/priority.py        additive priority model
│   └── app/clip_tokenizer.py  dependency-free CLIP BPE
├── ml/scripts/          evaluation harness + figure/diagram generators
├── experiments/         versioned metrics, sweeps, ablations, figures
├── deliverables/        paper · report · logbook · slides · screenshots · demo
└── docs/                deliverable build scripts
```

---

## Evaluation

```bash
python3 ml/scripts/evaluate.py --fresh      # classification, dedup, latency, invariants
python3 ml/scripts/prompt_ablation.py       # val-tuned, test-untouched prompt ablation
python3 ml/scripts/make_figures.py          # 10 publication-grade figures
python3 ml/scripts/make_diagrams.py         # 8 UML / design diagrams
npm test                                     # 30-case suite
```

Outputs land in `experiments/` (JSON + CSV) and `experiments/figures/`.

### Two rules the harness enforces
1. **The test split is scored once per configuration.**
2. **No threshold is chosen on the test split** — they come from validation or from policy.

---

## Deliverables

| Artefact | Path |
|---|---|
| IEEE-format research paper (8 pp) | `deliverables/paper/paper.pdf` |
| Project report | `deliverables/report/CivicEye_AI_Project_Report.docx` |
| Capstone log-book | `deliverables/logbook/CivicEye_AI_Logbook.docx` |
| Mid-term slides (11) | `deliverables/ppt/CivicEye_Midterm.pptx` |
| End-term slides (15) | `deliverables/ppt/CivicEye_Endterm.pptx` |
| UML & design diagrams (8) | `deliverables/diagrams/` |
| Application screenshots (10) | `deliverables/screenshots/` |
| Demo recording (45 s) | `deliverables/demo/demo_civiceye.webm` |

Regenerate the documents with:

```bash
python3 docs/build_report.py
python3 docs/build_logbook.py
python3 docs/build_ppt.py
cd deliverables/paper && tectonic paper.tex
```

---

## Known limitations

Stated deliberately, because they are documented in the paper and the report:

- **Zero-shot cannot separate a blocked drain from a water leak.** Those two categories sit close in CLIP's embedding space. Drainage F1 is 0.000; the system declares the pair *confusable* and abstains to a joint review queue instead of guessing. A fine-tuned head is the recommended fix.
- **The evaluation set is small** (87 images, 224 pairs) — confidence intervals are wide.
- **Public imagery, not field imagery** — the held-out set is not from a municipal archive.
- **Regime B recall is 70 %** — same-defect-different-photo duplicates are proposed, not guaranteed; an officer confirms.
- **Demonstrator persistence** is a JSON snapshot; the PostgreSQL profile is the production path.

---

## Third-party components

- **CLIP ViT-B/32** (OpenAI) — MIT licence, executed as an ONNX graph.
- **ONNX Runtime** — Apache 2.0.
- React, Express, FastAPI, Recharts, Lucide — MIT / Apache 2.0.

No paid API is used anywhere in the system. All application, evaluation and pipeline code is original.

---

## Licence

Academic project — MIT World Peace University, 2026 – 2027.

---

## Note on excluded large artefacts

These are **not** in the workspace snapshot because of size; all are re-fetchable:

| Excluded | Size | How to restore |
|---|---|---|
| `ai-engine/models/*.onnx` | 580 MB | `bash scripts/fetch_models.sh` |
| `node_modules/` | 166 MB | `npm install` |
| `deliverables/demo/raw/` | 8.7 MB | intermediate recording; final `.webm` is kept |

Everything needed for submission — report, paper, log-book, decks, diagrams,
screenshots, demo video — lives in `deliverables/`.
