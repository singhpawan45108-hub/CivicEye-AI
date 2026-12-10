"""
CivicEye AI — Engine C: Transparent priority scoring & routing
==============================================================
Implements the additive, auditable priority model of paper Eq. 3:

    P = Bc + Cb + Lb + Db           (bounded to [0, 100])

Bc  base severity of the category      (water 85 … footpath 50)
Cb  confidence contribution            (conf − 0.85) × 40, clipped [0,10]
Lb  location-density bonus             open same-category reports in 500 m
Db  duplicate-cluster bonus            +5 when the report joins a cluster

Every term is returned to the API and rendered in the officer UI so that
a supervisor can audit *why* a complaint ranked where it did.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict

BASE_SEVERITY = {
    "water_leak": 85,
    "drainage": 80,
    "pothole": 75,
    "garbage": 65,
    "streetlight": 55,
    "footpath": 50,
    "unclassified": 45,
}

# Routing table — must stay identical to server/src/constants.js.
# Every category has exactly one owning department; there is no manual step.
DEPARTMENT_MAP = {
    "pothole": "Road & Infrastructure",
    "garbage": "Road & Infrastructure",
    "footpath": "Road & Infrastructure",
    "streetlight": "Electrical & Streetlight",
    "water_leak": "Water Supply",
    "drainage": "Drainage",
    "unclassified": "Central Grievance Cell",
}

# Per-category SLA (hours) by priority band — used for breach tracking / demo
SLA_HOURS = {
    "Critical": 4,
    "High": 12,
    "Medium": 48,
    "Low": 96,
}


@dataclass
class PriorityResult:
    score: float
    level: str
    base_severity: float
    confidence_bonus: float
    density_bonus: float
    duplicate_bonus: float
    department: str
    sla_hours: int
    rationale: list[str]

    def to_dict(self):
        return asdict(self)


def compute_priority(
    category: str,
    confidence: float,
    nearby_count: int = 0,
    is_duplicate: bool = False,
) -> PriorityResult:
    base = BASE_SEVERITY.get(category, 45)
    c_bonus = float(max(0.0, min(10.0, (confidence - 0.85) * 40)))
    if nearby_count >= 5:
        d_bonus = 8.0
    elif nearby_count >= 2:
        d_bonus = 5.0
    elif nearby_count == 1:
        d_bonus = 2.0
    else:
        d_bonus = 0.0
    dup_bonus = 5.0 if is_duplicate else 0.0

    score = round(max(0.0, min(100.0, base + c_bonus + d_bonus + dup_bonus)), 1)
    if score >= 80:
        level = "Critical"
    elif score >= 65:
        level = "High"
    elif score >= 45:
        level = "Medium"
    else:
        level = "Low"

    rationale = [
        f"Base severity for '{category}' = {base}",
        f"Model confidence {confidence:.2f} → {c_bonus:.1f} bonus",
        f"{nearby_count} open report(s) within 500 m → {d_bonus:.0f} density bonus",
    ]
    if dup_bonus:
        rationale.append(f"Joins an existing cluster → +{dup_bonus:.0f} duplicate bonus")

    return PriorityResult(
        score=score,
        level=level,
        base_severity=base,
        confidence_bonus=round(c_bonus, 1),
        density_bonus=d_bonus,
        duplicate_bonus=dup_bonus,
        department=DEPARTMENT_MAP.get(category, "Central Grievance Cell"),
        sla_hours=SLA_HOURS[level],
        rationale=rationale,
    )
