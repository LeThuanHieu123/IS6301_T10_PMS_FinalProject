"""INC-6 backup resource and a new L1 at Mid-Year (brief INC-06 AC-7): BR-45.2, BR-45.4, BR-45.7, BR-29.4, PM-27.
EMP-037 (Coordinator C02, L1 of EMP-038/039/040) leaves on 05/06 through the HRMS mock; his backup EMP-036 acts; then
HRMS sends the new Coordinator EMP-073 and moves Reports To (TS-33 change sets of INC-1)."""
import datetime as dt

import pytest
from inc6_helpers import CHR_007, EMP_038, EMP_039, L1_036, block, comment, go, login, open_mid_year, rate, sheet
from sqlalchemy import select

from app.data.feedback_tables import Feedback
from app.data.org_tables import Employee
from app.data.system_tables import AuditLog


def _hrms(client, h, set_id: str):
    r = client.post(f'/api/demo/hrms/changesets/{set_id}', headers=h)
    assert r.status_code == 200, r.text


@pytest.mark.br('BR-45.2', 'BR-45.7', 'BR-29.4')
@pytest.mark.req('PM-27')
def test_backup_acts_then_the_new_l1_takes_over(client, db):
    open_mid_year(db, dt.date(2026, 6, 5))
    hr = login(client, CHR_007)
    rate(client, login(client, EMP_038), 'GS-2026-038', 'Employee')
    rate(client, login(client, EMP_039), 'GS-2026-039', 'Employee')
    _hrms(client, hr, 'emp037-leaves')
    backup = login(client, L1_036)
    team = client.get('/api/team-review', headers=backup).json()
    assert {(r['emp_code'], r['acting_for']) for r in team['rows']} >= {('EMP-038', 'Hoàng Gia Huy'), ('EMP-039', 'Hoàng Gia Huy')}
    b = block(client, backup, 'GS-2026-038')
    assert b['rater'] == {'emp_code': 'EMP-036', 'full_name': 'Phạm Văn Toàn',
                          'acting_for': {'emp_code': 'EMP-037', 'full_name': 'Hoàng Gia Huy'}}
    assert comment(client, backup, 'GS-2026-038', 'Thầy Toàn làm thay thầy Huy.').status_code == 200
    rate(client, backup, 'GS-2026-038', 'L1')
    s038 = sheet(db, 'EMP-038')
    assert (s038.status, s038.my_l1_submitted_by) == ('MY Manager-Rated', 'EMP-036')
    a = db.scalar(select(AuditLog).where(AuditLog.entity_key == 'GS-2026-038', AuditLog.event == 'submit_my_l1'))
    assert (a.actor_emp, a.on_behalf_of) == ('EMP-036', 'EMP-037')
    f = db.scalar(select(Feedback).where(Feedback.goal_sheet_id == 'GS-2026-038', Feedback.phase == 'MY'))
    assert (f.from_emp_code, f.from_role, f.on_behalf_of) == ('EMP-036', 'L1 Manager', 'EMP-037')
    assert block(client, login(client, EMP_038), 'GS-2026-038')['comments'][0]['acting_for'] == 'Hoàng Gia Huy'
    go(db, dt.date(2026, 6, 10))
    _hrms(client, hr, 'new-coordinator-c02')
    assert client.post('/api/accounts', json={'emp_code': 'EMP-073', 'manual_roles': [], 'campuses': []}, headers=hr).status_code == 200
    assert client.get('/api/goal-sheets/GS-2026-039/mid-year', headers=login(client, L1_036)).status_code == 403   # backup stops
    new = login(client, 'khang.md.073@growthgroup.demo')
    b = block(client, new, 'GS-2026-039')
    assert b['viewer'] == 'L1' and b['rater']['acting_for'] is None and 'save_l1' in b['allowed_actions']
    rate(client, new, 'GS-2026-039', 'L1')
    assert sheet(db, 'EMP-039').my_l1_submitted_by == 'EMP-073'
    assert sheet(db, 'EMP-038').my_l1_submitted_by == 'EMP-036'                  # done before the change: kept
    old = block(client, new, 'GS-2026-038')
    assert old['l1_side']['submitted_by'] == 'Phạm Văn Toàn' and old['comments'][0]['author'] == 'Phạm Văn Toàn'


@pytest.mark.br('BR-45.4')
@pytest.mark.req('PM-27')
def test_a_backup_never_rates_his_own_goal_sheet_and_no_usable_backup_means_nobody(client, db):
    open_mid_year(db, dt.date(2026, 6, 5))
    db.get(Employee, 'EMP-037').backup_resource = 'EMP-039'      # HRMS data (outside system): backup is one of the team
    db.flush()
    _hrms(client, login(client, CHR_007), 'emp037-leaves')
    me = login(client, EMP_039)
    rows = {r['emp_code'] for r in client.get('/api/team-review', headers=me).json()['rows']}
    assert rows == {'EMP-038', 'EMP-040'}                        # never his own
    own = block(client, me, 'GS-2026-039')
    assert own['viewer'] == 'EMP' and own['rater'] is None and 'save_l1' not in own['allowed_actions']
    db.get(Employee, 'EMP-037').backup_resource = 'EMP-036'
    acc = client.get('/api/accounts', headers=login(client, CHR_007)).json()
    toan = next(a for a in (acc['rows'] if isinstance(acc, dict) else acc) if a['emp_code'] == 'EMP-036')
    lock = client.post(f'/api/accounts/{toan["username"]}/lock', json={'revision': toan.get('revision')}, headers=login(client, CHR_007))
    assert lock.status_code == 200, lock.text
    assert block(client, login(client, EMP_038), 'GS-2026-038')['rater'] is None   # no usable backup: nobody rates
