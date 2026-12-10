# Complaint routing in CivicEye AI

**Status:** implemented and verified end-to-end (submission → department queue → resolution → live sync).

This document describes exactly what happens between a citizen pressing **Submit** and an
officer in a department seeing the ticket in their work queue. There is no admin step
anywhere in that path.

---

## 1. The rule in one table

| Citizen's photo shows | AI category | Department that receives it |
|---|---|---|
| Broken road surface | `pothole` | **Road & Infrastructure** |
| Garbage, dumped waste | `garbage` | **Road & Infrastructure** |
| Footpath blocked / occupied | `footpath` | **Road & Infrastructure** |
| Broken or dark streetlight | `streetlight` | **Electrical & Streetlight** |
| Water leak, pipe burst | `water_leak` | **Water Supply** |
| Blocked drain, sewage | `drainage` | **Drainage** |
| Nothing recognisable | `unclassified` | *nothing yet — see §4* |

This table lives in `server/src/constants.js` (`CATEGORIES[*].department`), is exposed
read-only at `GET /api/system/taxonomy`, and is the only source of department names in the
stack. `ai-engine/app/priority.py` and `client/src/lib/departments.js` mirror it.

---

## 2. What happens on submit

```
POST /api/complaints  (photo + lat/lng + optional note)
        │
        ├─ AI analysis            CLIP zero-shot, 6 categories        aiClient.js
        ├─ routeComplaint()       category → department → officer     routing.js
        ├─ persist                status = 'Assigned', routing{}       complaintService.js
        ├─ audit row              status_history: null → Assigned
        ├─ notifications          citizen + that department's officers
        └─ Socket.IO              new_complaint → citizen, dept:<department>, admins
```

Two fields on the row carry the whole story:

```json
{
  "status": "Assigned",
  "department": "Water Supply",
  "assigned_officer": 5,
  "officer_name": "Anjali More",
  "routing": {
    "assigned_at": "2026-12-02T13:25:55.393Z",
    "department": "Water Supply",
    "reason": "Auto-assigned to Water Supply · Anjali More (96% confidence)",
    "confirmed_by_citizen": false
  },
  "pending_confirmation": false
}
```

`routing.assigned_at` being non-null is the machine-checkable proof that a human never
dispatched the ticket; the admin dashboard reports it as **auto-assign rate**.

### Officer selection

`pickOfficer(department)` chooses the least-loaded officer in that department
(open tickets weighted ×10, history breaks ties, id breaks remaining ties). If the
department has no registered officer the complaint still lands in the department room
(`dept:<name>`) and any officer of that department can pick it up — routing never fails.

---

## 3. The four departments and their queues

| Department | Officer account | Password | Receives |
|---|---|---|---|
| Road & Infrastructure | `road@civiceye.in` | `officer123` | pothole, garbage, footpath |
| Electrical & Streetlight | `electrical@civiceye.in` | `officer123` | streetlight |
| Water Supply | `water@civiceye.in` | `officer123` | water leak |
| Drainage | `drainage@civiceye.in` | `officer123` | drainage |

Officers see **only** their own department (`GET /api/complaints` is scoped server-side by
`req.user.department`), and cannot read or transition another department's ticket — that is
a `403`, covered by a test.

---

## 4. When the AI is not sure (the only human decision left)

The engine's review gates fire when confidence < 0.30, the top-2 margin < 0.04, or the top
two categories are a declared confusable pair. The Node layer adds a stricter routing
threshold: **`AUTO_ASSIGN_MIN_CONFIDENCE = 0.45`** (`server/src/constants.js`).

When a photo fails that gate:

1. `POST /api/complaints/analyze` returns the ranking plus `will_auto_assign: false`
   — nothing is saved.
2. The citizen sees one question in the same screen: *"Which of these is it?"* with the six
   categories and the department each one goes to.
3. On submit, the answer is sent as `category`; the complaint is created, routed with
   confidence 1 and status **Assigned** in the same request.
4. If the citizen skips the question, the complaint is filed as `Open` with
   `pending_confirmation: true` and `department: "Central Grievance Cell"`. It is **not** in
   any department queue and **not** in an admin dispatch list; the citizen's own dashboard
   shows "one quick thing from you", and answering calls
   `POST /api/complaints/:id/confirm` which routes it instantly.

The admin never decides a category. The citizen does, only when the model cannot.

---

## 5. Officer actions

| Action | Endpoint | Effect |
|---|---|---|
| Start work | `PATCH /api/complaints/:id/status` `{status:'In Progress', remark}` | status, `started_at`, actor recorded |
| Mark resolved | `PATCH … {status:'Resolved', remark}` | `resolved_at` set, SLA closed |
| Close | `PATCH … {status:'Closed', remark}` | terminal |
| Note without status change | `POST /api/complaints/:id/remarks` `{remark}` | audit row, citizen notified |
| Merge duplicate | `POST /api/complaints/:id/merge` `{parentId}` | parent priority recalculated |

Every transition is validated against the state machine
(`Open → Assigned → In Progress → Resolved → Closed`, with the documented regressions) and
writes one `status_history` row carrying actor, remark and timestamp.

---

## 6. Realtime sync

`socket.js` joins three kinds of room: `user:<id>`, `dept:<department>` and `admins`.
One helper in `routes/complaints.js` (`fanout`) emits to all of them:

| Event | Emitted to | UI effect |
|---|---|---|
| `new_complaint` | citizen, `dept:<department>`, `admins` | officer toast + queue refresh |
| `status_update` | citizen, department, admins | detail page and list refresh live |
| `assigned_to_you` (notification) | the chosen officer | bell badge |

Verified in a browser: with the citizen's ticket page open and no reload, an officer moving
the ticket to *In Progress* with a remark appeared on the citizen's page as *In Progress*
plus the remark text.

---

## 7. What the admin portal is for now

Monitoring only — `/app` is titled **City monitoring** and contains:

- **Automatic routing table** — category → department → open / in queue / resolved.
- **Assignment health** — auto-assign rate (auto-routed ÷ total) and per-department volume.
- **Unassigned tickets awaiting a citizen answer** — the only non-routed bucket, with the
  fallback pool named (`Central Grievance Cell`).
- Live feed showing **Assigned to** (officer or "awaiting citizen") instead of a priority
  column that implied triage.

There is no assign / reassign / dispatch control anywhere in the admin UI, by design.

---

## 8. Data model additions

| Field | Type | Meaning |
|---|---|---|
| `routing.assigned_at` | ISO string \| null | when the department received it |
| `routing.department` | string | department at assignment time |
| `routing.reason` | string | human sentence for the audit trail |
| `routing.confirmed_by_citizen` | boolean | came from the confirmation prompt |
| `pending_confirmation` | boolean | true only for the citizen-confirmation path |
| `last_remark` | string | most recent remark, shown in queue rows |
| `started_at` | ISO string | first move to In Progress |

`db.update()` now re-indexes secondary indexes when an indexed column changes, so a
complaint that is re-routed (department change after citizen confirmation) disappears from
the old department's queue and appears in the new one immediately.

---

## 9. Verification

```
cd server && npm test          # 38 pass, 1 skip, 0 fail
```

New coverage added for this feature:

- every category → owning department (6 assertions × 3 sources)
- every routed department is a real operating department (4 of them)
- confident classification ⇒ `assigned`, `status = 'Assigned'`
- low confidence / review gate / unknown label ⇒ `Open`, no officer
- HTTP: submitting each of the six descriptions lands in the right department as
  `Assigned` with `routing.assigned_at` set
- HTTP: the department officer's queue immediately contains the new complaint
- HTTP: an officer receives `403` for another department's ticket

Manual browser walkthrough (Playwright, three roles in one session):

1. Citizen uploads a pothole photo → panel shows *Pothole / Road Damage · 96% · will go to
   Road & Infrastructure* → Submit → *CMP-2026-047 is with Road & Infrastructure*, status
   **Assigned**.
2. Citizen uploads an unreadable photo → *"We could not read this photo confidently"* →
   picks *Water Leak* → Submit → *CMP-2026-048 is with Water Supply*.
3. Water officer's queue shows CMP-2026-048; the roads officer's queue does not.
4. Officer clicks **Start work**, edits the remark, confirms → citizen's open ticket page
   flips to *In Progress* with the remark, without a reload.
5. Admin console shows auto-assign rate, the routing table, and the live feed with the
   officer name — no dispatch controls.

---

## 10. Design notes (why it is built this way)

- **The routing decision is a pure function.** `routeComplaint()` writes nothing, so the
  routing table can be exhaustively tested without a database and cannot drift between the
  API, the tests and the seed data.
- **One department per category, not a matcher.** A rule engine that guesses between
  departments reintroduces exactly the human judgement this feature removes. When the model
  is unsure, the *citizen* answers — a person who was standing in front of the problem.
- **`Open` is not a backlog.** It exists only while a citizen is answering the category
  question, which is why the stepper renders it as *Confirm*. Any `Open` ticket in the data
  is therefore a pending question, never unassigned work.
- **Monitoring is data, not buttons.** The admin page proves the pipeline works
  (auto-assign rate) instead of offering a manual override that would hide failures.
