from __future__ import annotations

# Target counts used to compute "evidence coverage" on the dashboard.
CATEGORY_TARGETS: dict[str, int] = {
    "achievement": 8,
    "leadership": 6,
    "dispute": 4,
    "cost_saving": 4,
    "delay": 3,
    "risk": 5,
}

CATEGORY_LABELS: dict[str, str] = {
    "achievement": "Quantified achievement",
    "leadership": "Leadership action",
    "dispute": "Dispute / OEM conflict",
    "cost_saving": "Cost saving",
    "delay": "Delay recovery",
    "risk": "Risk mitigation",
}
