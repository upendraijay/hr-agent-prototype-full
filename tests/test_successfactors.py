from app.successfactors.client import SuccessFactorsClient

def test_get_org_members():
    sf = SuccessFactorsClient()
    members = sf.get_org_members_by_uid("u12345")
    assert len(members) == 3
    assert members[0]["uid"] == "u12345"

def test_get_team_capex():
    sf = SuccessFactorsClient()
    capex = sf.get_team_capex("u12345", year=2025)
    assert capex["year"] == 2025
    assert capex["headcount"] == 3

def test_get_leave_balance():
    sf = SuccessFactorsClient()
    leave = sf.get_leave_balance("u12345")
    assert "annual_leave_remaining" in leave
