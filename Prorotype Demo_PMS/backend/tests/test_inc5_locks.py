"""INC-5 locks and history (brief INC-05 AC-8, AC-9): TS-21.3 (BR-35.10, DR-42@INC-5), TS-24.2 (BR-38.5, BR-38.8),
BR-38.10@INC-5, BR-29.2 (L1 of a goal sheet follows Reports To), BR-39.1 (a goal sheet is a snapshot)."""
import datetime as dt

import pytest
from conftest import login
from inc2_helpers import detail_form
from inc3_helpers import form_of
from inc5_helpers import CAHR_C01, CHR_004, CHR_007, CHR_011, go, goals_2026, lines, requests_2026, sheet

from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.scenarios.inc3_library import publish_2026
from app.services.cycle.stage import goal_assignment_started


def _c01(db) -> AppraisalCycle:
    return db.query(AppraisalCycle).filter_by(cycle_code='CYC-2026', org_code='C01').one()


@pytest.mark.ts('TS-21.3')
@pytest.mark.br('BR-35.10')
@pytest.mark.req('DR-42@INC-5')
def test_ts21_3_lock_days_and_mid_year_start_locked_once_goals_are_given(client, db):
    publish_2026(db)
    go(db, dt.date(2026, 1, 14))
    assert not goal_assignment_started(db, _c01(db))                       # 14/01: Active, templates New, no goal sheet yet
    hc = login(client, CAHR_C01)
    c = client.get(f'/api/cycles/{_c01(db).id}', headers=hc).json()
    assert 'my_start_date' in c['editable_fields']
    rev = client.get('/api/templates/TPL-TCH', headers=hc).json()['campus']['revision']
    first = client.post('/api/templates/TPL-TCH/campus/C01/apply', json={'mode': 'follow', 'revision': rev}, headers=hc)
    assert first.status_code == 200, first.text                            # first Apply of C01 at 2.2 gives goals (v19)
    assert goal_assignment_started(db, _c01(db))
    h = login(client, CHR_004)
    p = client.get('/api/policies/POL-2026', headers=h).json()
    assert p['locked_fields']['goal_lock_days'] == 'Khóa: CYC-2026 C01 đã bắt đầu giao mục tiêu (BR-35.10)'
    r = client.put('/api/policies/POL-2026', json=detail_form(p, goal_lock_days=20, change_reason='Thử'), headers=h)
    assert r.status_code == 409 and r.json()['code'] == 'BR-35.10'
    c = client.get(f'/api/cycles/{_c01(db).id}', headers=hc).json()
    assert c['editable_fields'] == ['cycle_name']
    moved = client.put(f'/api/cycles/{c["id"]}', json={**c, 'my_start_date': '2026-06-10'}, headers=hc)
    assert moved.status_code == 409 and moved.json()['code'] == 'BR-35.10'
    assert _c01(db).goal_lock_date == dt.date(2026, 5, 2)


@pytest.mark.ts('TS-24.2')
@pytest.mark.br('BR-38.5', 'BR-38.8')
def test_ts24_2_revoked_template_new_person_and_delete(client, db):
    """25/04: EMP-011 revokes TPL-TCH (TS-24.1); a new teacher of C01 gets no TPL-TCH (chưa có template); the goal sheets
    already given keep their lines; TPL-TCH cannot be deleted (goal sheets were submitted)."""
    requests_2026(db)
    go(db, dt.date(2026, 4, 25))
    hr = login(client, CHR_011)
    t = client.get('/api/templates/TPL-TCH', headers=hr).json()
    assert client.post('/api/templates/TPL-TCH/revoke', json={'revision': t['revision'], 'reason': 'Rà lại'}, headers=hr).status_code == 200
    before = {k: (x.weight_in_kra, x.rubric) for k, x in lines(db, sheet(db, 'EMP-022')).items()}
    from app.data.org_tables import Employee
    db.add(Employee(emp_code='EMP-082', full_name='Giáo viên mới C01', work_email='new.082@growthgroup.demo', org_code='C01',
                    dept_code='DEP-ACA', designation_code='DES-TCH', reports_to='EMP-020', status='Active'))
    db.flush()
    acc = client.post('/api/accounts', json={'emp_code': 'EMP-082', 'manual_roles': [], 'campuses': []}, headers=login(client, CHR_007))
    assert acc.status_code == 200
    new = sheet(db, 'EMP-082')
    assert (new.status, new.exception_reason) == ('Exception', 'no_template')
    after = {k: (x.weight_in_kra, x.rubric) for k, x in lines(db, sheet(db, 'EMP-022')).items()}
    assert after == before and sheet(db, 'EMP-022').status == 'Assigned'
    t = client.get('/api/templates/TPL-TCH', headers=hr).json()
    assert t['has_submitted_goal'] is True and 'delete' not in t['allowed_actions']
    gone = client.delete(f'/api/templates/TPL-TCH?revision={t["revision"]}', headers=hr)
    assert gone.status_code == 409


@pytest.mark.br('BR-38.10@INC-5', 'BR-39.1')
def test_goal_sheets_never_follow_template_changes(client, db):
    """BR-39.1: a later template change (revoke, rubric edit, removing C05 from Cơ sở áp dụng, publish v2) leaves the given
    goal sheets as they are (BR-38.10: goal sheet đã giao giữ nguyên)."""
    goals_2026(db)
    keep = {e: {k: (x.weight_in_kra, x.rubric) for k, x in lines(db, sheet(db, e)).items()} for e in ('EMP-067', 'EMP-022')}
    h = login(client, CHR_004)
    d = client.get('/api/templates/TPL-TCH', headers=h).json()
    client.post('/api/templates/TPL-TCH/revoke', json={'revision': d['revision'], 'reason': 'Bỏ C05'}, headers=h)
    d = client.get('/api/templates/TPL-TCH', headers=h).json()
    r = client.put('/api/templates/TPL-TCH', json=form_of(d, applicable_campus_codes=['C01', 'C02', 'C03', 'C04']), headers=h)
    assert r.status_code == 200, r.text
    assert client.post('/api/templates/TPL-TCH/publish', json={'revision': r.json()['revision']}, headers=h).status_code == 200
    for e, old in keep.items():
        gs = sheet(db, e)
        assert {k: (x.weight_in_kra, x.rubric) for k, x in lines(db, gs).items()} == old and gs.template_code == 'TPL-TCH'


@pytest.mark.br('BR-29.2')
def test_l1_of_a_goal_sheet_follows_reports_to(client, db):
    """HRMS moves EMP-022 under EMP-024: the 2026 goal sheet follows, the Closed 2025 one stays (history)."""
    goals_2026(db)
    h = login(client, CHR_004)
    r = client.post('/api/demo/hrms/employee-change', json={'emp_code': 'EMP-022', 'reports_to': 'EMP-024'}, headers=h)
    assert r.status_code == 200, r.text
    assert sheet(db, 'EMP-022').l1_emp_code == 'EMP-024' and sheet(db, 'EMP-022', 2025).l1_emp_code == 'EMP-020'
    assert db.query(GoalSheet).filter_by(l1_emp_code='EMP-024', cycle_code='CYC-2026').count() == 3      # EMP-025, EMP-026 + EMP-022
