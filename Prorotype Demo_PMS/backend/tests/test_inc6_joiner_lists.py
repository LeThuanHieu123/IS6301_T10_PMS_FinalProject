"""INC-6 a joiner's Mid-Year (TS-35.2, BR-13.6@INC-6), menu 5 and menu 6 entry points (PM-19, PM-18), scope of the
Mid-Year block (BR-36.9@INC-6), the 2025 data of seed L4 and the INC-6 scenarios (brief INC-06 AC-1, AC-8, AC-9)."""
import datetime as dt

import pytest
from inc6_helpers import (
    CAHR_C01,
    CAHR_C01_075,
    CHR_007,
    EMP_022,
    L1_036,
    L1_037,
    L1_046,
    block,
    go,
    kpis,
    lines,
    login,
    open_mid_year,
    rate,
    sheet,
)
from sqlalchemy import select

from app.data.goal_tables import GoalSheet
from app.data.library_tables import Kpi
from app.scenarios.inc5_goal import submit_as_employee
from app.scenarios.inc6_midyear import my_2026
from app.services.rating import progress


@pytest.mark.ts('TS-35.2')
@pytest.mark.br('BR-13.6@INC-6')
def test_ts35_2_a_teacher_who_joined_in_june_does_mid_year_like_everybody(client, db):
    open_mid_year(db, dt.date(2026, 6, 15))
    hr = login(client, CHR_007)
    assert client.post('/api/demo/hrms/changesets/teacher-a-c03', headers=hr).status_code == 200
    assert client.post('/api/accounts', json={'emp_code': 'EMP-080', 'manual_roles': [], 'campuses': []}, headers=hr).status_code == 200
    go(db, dt.date(2026, 6, 20))
    submit_as_employee(db, sheet(db, 'EMP-080'))
    a = login(client, 'nguyen.vt.080@growthgroup.demo')
    assert all(x.target == db.get(Kpi, k).target for k, x in lines(db, sheet(db, 'EMP-080')).items())   # full-year target
    rate(client, a, 'GS-2026-080', 'Employee')
    go(db, dt.date(2026, 7, 20))
    out = rate(client, login(client, L1_046), 'GS-2026-080', 'L1')
    assert out['status'] == 'MY Manager-Rated' and out['l1_side']['submitted_by'] == 'Ngô Tuấn Kiệt'


@pytest.mark.req('PM-19', 'PM-18')
def test_menu_5_and_menu_6(client, db):
    my_2026(db)                                                   # S-MY2026 (01/07/2026)
    l1 = login(client, L1_037)
    t = client.get('/api/team-review', headers=l1).json()
    assert t['cycle'] == 'CYC-2026' and [c['code'] for c in t['cycles']] == ['CYC-2026', 'CYC-2025']
    cards = {r['emp_code']: r['card'] for r in t['rows']}
    assert cards == {'EMP-038': 'waiting_self', 'EMP-039': 'done', 'EMP-040': 'waiting_self'}
    row39 = next(r for r in t['rows'] if r['emp_code'] == 'EMP-039')
    assert row39['comments'] == 10 and row39['self_submitted_at'] and row39['l1_submitted_at'] and row39['acting_for'] is None
    assert client.get('/api/team-review?cycle=CYC-2025', headers=l1).json()['rows'][0]['status'] == 'Pre-Normalized'   # seed L5 (INC-7b)
    me = login(client, EMP_022)
    assert client.get('/api/team-review', headers=me).status_code == 403                    # menu 5: L1 only
    m = client.get('/api/my-appraisal', headers=me).json()
    assert (m['cycle'], m['goal_sheet_id']) == ('CYC-2026', 'GS-2026-022')
    assert client.get('/api/my-appraisal?cycle=CYC-2025', headers=me).json()['goal_sheet_id'] == 'GS-2025-022'
    old = block(client, me, 'GS-2025-022')
    assert old['allowed_actions'] == [] and old['status'] == 'Pre-Normalized'                # 2025: read only (seed L5, INC-7b)
    assert client.get('/api/my-appraisal', headers=login(client, L1_036)).status_code == 403    # Principal: L1 only (DR-52)


@pytest.mark.br('BR-36.9@INC-6')
def test_a_campus_hr_never_sees_the_mid_year_of_another_campus_hr(client, db):
    open_mid_year(db)
    other = login(client, CAHR_C01)
    assert client.get('/api/goal-sheets/GS-2026-075/mid-year', headers=other).status_code == 403
    own = block(client, login(client, CAHR_C01_075), 'GS-2026-075')
    assert own['viewer'] == 'EMP' and 'save_l1' not in own['allowed_actions']


def test_seed_l4_and_the_2026_scenario(db):
    """AC-1: the 43 goal sheets of 2025 went through Mid-Year (MY Completed, now Pre-Normalized after seed L5 of INC-7b) with
    both sides on every KPI, each level = its suggestion."""
    s25 = list(db.scalars(select(GoalSheet).where(GoalSheet.cycle_code == 'CYC-2025')))
    assert len(s25) == 43 and {g.status for g in s25} == {'Pre-Normalized'} and {g.my_incomplete for g in s25} == {'N'}
    for g in s25[:10]:
        assert g.my_l1_submitted_by == g.l1_emp_code
        for x in lines(db, g).values():
            assert progress.evaluate(x, 'MY', x.my_self_achievement)['suggested'] == x.my_self_level
            assert progress.evaluate(x, 'MY', x.my_l1_achievement)['suggested'] == x.my_l1_level
    my_2026(db)
    s26 = list(db.scalars(select(GoalSheet).where(GoalSheet.cycle_code == 'CYC-2026')))
    count = {s: sum(1 for g in s26 if g.status == s) for s in {g.status for g in s26}}
    assert count == {'Assigned': 2, 'Goal Submitted': 3, 'MY Self-Rated': 18, 'MY Manager-Rated': 20}
    com03 = kpis_of(db, 'EMP-022')['COM-03']
    assert (com03.my_self_achievement, com03.my_l1_achievement) == (15, 15)                    # TS-36.1 number from the LMS


def kpis_of(db, emp: str):
    return lines(db, sheet(db, emp))


def test_no_kpi_of_menu_6_is_hidden_from_its_owner(client, db):
    open_mid_year(db)
    b = block(client, login(client, EMP_022), 'GS-2026-022')
    assert b['counts']['kpis'] == 11 and len(kpis(b)) == 11 and b['self_side']['visible']
