"""Salary benchmarks (USD/month gross) for senior wind EPC roles in target countries.

Numbers are conservative anchor points for a personal benchmarking tool — they
are not authoritative market data. Update via /api/salary endpoints or seed JSON.
"""
from __future__ import annotations

# (role_family, seniority, country) -> (p25, p50, p75)
SEED_SALARY: list[dict] = []

_ROLES = [
    "site_manager",
    "construction_manager",
    "project_manager",
    "owner_engineer",
    "commissioning_manager",
    "qaqc_manager",
    "om_manager",
]

_COUNTRY_FACTORS = {
    "VN": 0.55,
    "TH": 0.75,
    "PH": 0.70,
    "TW": 1.20,
    "AU": 2.10,
}

_BASE_USD_MONTH = {
    "site_manager": 4200,
    "construction_manager": 4800,
    "project_manager": 5200,
    "owner_engineer": 4600,
    "commissioning_manager": 4400,
    "qaqc_manager": 3800,
    "om_manager": 3600,
}

_SENIORITY_FACTORS = {"mid": 0.80, "senior": 1.00, "lead": 1.25}


def build_seed_salary() -> list[dict]:
    rows: list[dict] = []
    for role in _ROLES:
        base = _BASE_USD_MONTH[role]
        for sen, sf in _SENIORITY_FACTORS.items():
            for country, cf in _COUNTRY_FACTORS.items():
                p50 = round(base * sf * cf, 0)
                p25 = round(p50 * 0.85, 0)
                p75 = round(p50 * 1.20, 0)
                rows.append(
                    {
                        "role_family": role,
                        "seniority": sen,
                        "country": country,
                        "currency": "USD",
                        "period": "month",
                        "p25": p25,
                        "p50": p50,
                        "p75": p75,
                        "source": "wsmo-internal",
                        "sample_size": 1,
                    }
                )
    return rows
