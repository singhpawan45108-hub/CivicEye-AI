# CivicEye AI — Start Here

**CivicEye AI — An AI-Powered Smart Civic Issue Detection and Management System**
MIT World Peace University, Kothrud, Pune · Department of Computer Engineering and Technology · 2026–2027

---

## 1. What to open first

| If you need… | Open this |
|---|---|
| **Main project report** (print/submit) | `deliverables/report/CivicEye_AI_Project_Report_BW.docx` |
| **Internship-style logbook** | `deliverables/logbook/CivicEye_AI_Logbook.docx` |
| **Mid-term presentation** (11 slides) | `deliverables/ppt/CivicEye_Midterm.pptx` |
| **End-term presentation** (15 slides) | `deliverables/ppt/CivicEye_Endterm.pptx` |
| **IEEE conference paper** (8 pages) | `deliverables/paper/paper.pdf` |
| **Source for the paper** | `deliverables/paper/paper.tex` |
| **Diagrams** (PNG, 300 dpi) | `deliverables/diagrams/` |
| **UI screenshots** (10 screens) | `deliverables/screenshots/` |
| **Screen recording of the demo** | `deliverables/demo/demo_civiceye.webm` |

Everything in `deliverables/` is **strictly black and white**: no colour appears in
the report, the logbook, the slides or the paper, including the logos, which were
converted to grayscale. The report follows the university template: Times New
Roman, single page border, roman folios for the front matter and arabic folios for
the body, a divider page for each chapter, grey table header rows, and the
individual-contribution Part B for each student.

---

## 2. Before you submit — fill these in

The report and logbook carry placeholders that only you can supply:

- [ ] **PRNs** — verify the four numbers on the cover and in Part B.
- [ ] **Certificate** — HoD / Program Director name and designation, if it differs
      from *Dr. Balaji M Patil*.
- [ ] **Signatures** — the guide and director blocks are left unsigned on purpose.
- [ ] **Date** — the `Date: ________` line on the certificate.
- [ ] **Publication status** — the paper is described as *under review*; change it
      if it has been accepted or published.

Do a final read of the Acknowledgement and Abstract for anything personal you
want to add — those are the two pages examiners read first.

---

## 3. Running the system

```bash
# 1. Python dependencies for the AI tier
python3 -m pip install -r ai-engine/requirements.txt

# 2. Fetch the model weights (deleted to keep the archive small)
bash scripts/fetch_models.sh

# 3. Seed the database and start the API
cd server && npm install && npm run seed && npm run dev

# 4. In a second terminal, start the client
cd client && npm install && npm run dev
```

The app is then at `http://localhost:5173`.

### How a complaint reaches a department

A photo is classified, and the category decides the department before the response is
written — there is no admin step and no queue to work through:

| Photo shows | Department |
|---|---|
| Pothole, garbage, footpath encroachment | Road & Infrastructure |
| Streetlight | Electrical & Streetlight |
| Water leak | Water Supply |
| Blocked drainage | Drainage |

The complaint is stored as **Assigned** with the department, the officer and an audit row,
and is pushed over Socket.IO to that department's room immediately. If the model is not
confident it does not guess a department — the citizen is asked to confirm the category,
and that answer routes it. Full detail: **`docs/AUTO_ASSIGNMENT.md`**.

### Try the workflow in 60 seconds

1. Sign in as the **citizen**, go to *Report Issue*, drop a pothole photo → the panel names
   *Pothole / Road Damage* and *Road & Infrastructure* → **Submit & auto-assign**.
2. In a second browser (or incognito) sign in as `water@civiceye.in` — the complaint is not
   there. Sign in as `road@civiceye.in` — it is, already **Assigned**.
3. Click **Start work**, edit the remark, confirm. The citizen's page flips to *In Progress*
   with the remark, without a reload.
4. Drop a blank/unreadable photo as the citizen to see the *"Which of these is it?"*
   confirmation path, then confirm → it routes on the spot.
5. Sign in as the admin: the console shows the routing table, the auto-assign rate and the
   live feed with officer names — no assign buttons, by design.

**Demo accounts**

| Role | Email | Password | Department queue |
|---|---|---|---|
| Citizen | `citizen@civiceye.in` | `citizen123` | — |
| Officer | `road@civiceye.in` | `officer123` | Road & Infrastructure (pothole, garbage, footpath) |
| Officer | `electrical@civiceye.in` | `officer123` | Electrical & Streetlight |
| Officer | `water@civiceye.in` | `officer123` | Water Supply |
| Officer | `drainage@civiceye.in` | `officer123` | Drainage |
| Admin | `admin@civiceye.in` | `admin123` | monitoring only — no assignment |

---

## 4. Reproducing the numbers in the report

Every metric quoted in the report and the paper is read from
`experiments/*.json`, which are written by the evaluation harness. To regenerate
them from scratch:

```bash
python3 ml/scripts/evaluate.py --fresh
```

The headline results are:

| Metric | Value |
|---|---|
| Top-1 classification accuracy | 73.6 % (n = 87 held-out images) |
| Macro-F1 | 73.5 % |
| Accuracy on auto-accepted queries | 85.3 % at 86.2 % coverage |
| Duplicate detection F1 | 0.934 (P 0.992, R 0.882) |
| Prompt ablation gain | +0.239 |
| Latency p50 / p95 / p99 | 166 / 220 / 242 ms |
| Priority invariants satisfied | 168 / 168 |
| Tests | 38 pass, 1 skip, 0 fail |

**The drainage class scores F1 = 0.0 and the report says so explicitly** in
§10.6. This is a real negative result — the held-out set contained no drainage
example the model had seen enough of — and it is discussed rather than hidden.

---

## 5. Rebuilding the documents

The documents are generated, not hand-edited, so a content change means a
rebuild:

```bash
python3 docs/make_bw_assets.py     # regenerate grayscale logos, figures, diagrams
python3 docs/build_report_bw.py    # → deliverables/report/CivicEye_AI_Project_Report_BW.docx
python3 docs/build_logbook.py      # → deliverables/logbook/CivicEye_AI_Logbook.docx
python3 docs/build_ppt.py          # → deliverables/ppt/*.pptx
cd deliverables/paper && /home/user/.local/bin/tectonic paper.tex
```

To check the layout without opening Word:

```bash
python3 docs/render_docx.py deliverables/report/CivicEye_AI_Project_Report_BW.docx /tmp/pages
```

---

## 6. Repository layout

```
CivicEye-AI/
├── client/            React front end (three role-scoped experiences)
├── server/            Node/Express API, Socket.IO, SQLite
├── ai-engine/         Zero-shot classifier, hybrid de-duplication, priority
├── ml/                Dataset construction, evaluation harness, figure scripts
├── experiments/       Metrics JSON — the single source of truth for all numbers
├── docs/              Document generators and the black-and-white asset pipeline
└── deliverables/      The documents you submit
```

---

*All figures in this project are reproducible from `experiments/`. If a number
appears in the report, a script in `ml/scripts/` produced it.*
