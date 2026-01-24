from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Any


# Deterministic mocked data (no SAP integration).
_ORG = {
    "u12345": [
        {"uid": "u12345", "name": "Upendra Vijay", "title": "Engineer", "manager_uid": "u20000"},
        {"uid": "u30000", "name": "Asha Singh", "title": "Engineer", "manager_uid": "u20000"},
        {"uid": "u40000", "name": "Ravi Patel", "title": "QA Engineer", "manager_uid": "u20000"},
    ],
    "u99999": [
        {"uid": "u99999", "name": "Demo User", "title": "Analyst", "manager_uid": "u88888"},
    ],
}

_TEAM_CAPEX = {
    "u12345": {"year": 2025, "currency": "USD", "comp_total": 450000, "bonus_total": 60000, "headcount": 3},
    "u99999": {"year": 2025, "currency": "USD", "comp_total": 120000, "bonus_total": 10000, "headcount": 1},
}

_LEAVE = {
    "u12345": {"as_of": "2026-01-01", "annual_leave_remaining": 12, "sick_leave_remaining": 6},
    "u99999": {"as_of": "2026-01-01", "annual_leave_remaining": 8, "sick_leave_remaining": 4},
}


class SuccessFactorsClient:
    def get_org_members_by_uid(self, uid: str) -> List[Dict[str, Any]]:
        return list(_ORG.get(uid, []))

    def get_team_capex(self, uid: str, year: int) -> Dict[str, Any]:
        base = dict(_TEAM_CAPEX.get(uid, {"year": year, "currency": "USD", "comp_total": 0, "bonus_total": 0, "headcount": 0}))
        base["year"] = year
        return base

    def get_leave_balance(self, uid: str) -> Dict[str, Any]:
        return dict(_LEAVE.get(uid, {"as_of": "2026-01-01", "annual_leave_remaining": 0, "sick_leave_remaining": 0}))
