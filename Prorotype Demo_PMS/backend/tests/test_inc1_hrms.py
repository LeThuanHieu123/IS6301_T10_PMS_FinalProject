"""INC-1 HRMS mock (Demo tools) and TS-33.1: EMP-037 leaves, vacant L1 position with backup, new Coordinator
(BR-30.1, BR-30.3, BR-45.1, TR employee_inactive)."""
import pytest
from sqlalchemy import select

from app.core.config import settings
from app.data.access_tables import UserAccount
from app.data.org_tables import Employee
from app.data.system_tables import AuditLog, HrmsChange
from app.scenarios import registry
from tests.conftest import login
from tests.inc1_helpers import USERS, people, walk

VACANT_036 = 'Vị trí trống · Backup đang làm thay: Phạm Văn Toàn (EMP-036)'


def _chart(client, h, org, dept=None):
    r = client.get('/api/org-chart', params={'org': org, **({'dept': dept} if dept else {})}, headers=h)
    assert r.status_code == 200, r.text
    return r.json()


@pytest.mark.ts('TS-33.1')
@pytest.mark.br('BR-30.1', 'BR-30.3', 'BR-45.1')
@pytest.mark.req('TR-user_account.employee_inactive>locked', 'TR-user_account.create_account>active')
def test_ts33_1_coordinator_leaves_then_is_replaced(client, db):
    hr = login(client, USERS['CHR_C02'])
    old_token = login(client, USERS['L1_037'])
    r = client.post('/api/demo/hrms/changesets/emp037-leaves', headers=hr)
    assert r.status_code == 200 and r.json()['locked_accounts'] == [USERS['L1_037']]
    # account locked by the System, EMP-037 cannot log in, old token stops at once
    assert db.get(UserAccount, USERS['L1_037']).status == 'Locked'
    audit = db.scalars(select(AuditLog).where(AuditLog.entity_key == USERS['L1_037'])).one()
    assert (audit.event, audit.actor_role, audit.actor_emp) == ('employee_inactive', 'SYS', None)
    assert client.post('/api/auth/login', json={'username': USERS['L1_037'], 'password': settings.demo_password}).status_code == 401
    assert client.get('/api/auth/me', headers=old_token).status_code == 401
    assert {c.changeset for c in db.scalars(select(HrmsChange))} == {'emp037-leaves'}
    # org chart: no EMP-037; vacant box with the backup; the 3 teachers stay under it
    for dept in ('DEP-ACA', None):
        chart = _chart(client, hr, 'C02', dept)
        text = str(chart)
        assert 'EMP-037' not in text and 'Hoàng Gia Huy' not in text
        vacancy = [n for n, _ in walk(chart['roots']) if n['kind'] == 'vacancy']
        assert len(vacancy) == 1 and vacancy[0]['label'] == VACANT_036
        assert vacancy[0]['designation'] == 'Segment Coordinator' and vacancy[0]['backup']['emp_code'] == 'EMP-036'
        assert {c['emp_code'] for c in vacancy[0]['children']} == {'EMP-038', 'EMP-039', 'EMP-040'}
        assert vacancy[0]['direct_report_count'] == 3                              # CR-002 card
    whole = _chart(client, hr, 'C02')
    principal = next(n for n, _ in walk(whole['roots']) if n.get('emp_code') == 'EMP-036')
    assert any(c['kind'] == 'vacancy' for c in principal['children'])
    assert principal['direct_report_count'] == len(principal['children']) == 6     # 5 people + the vacant box
    # panel of each teacher: backup as in HRMS; Reports To shows the vacant position, not the person who left
    for code, backup in (('EMP-038', 'EMP-039'), ('EMP-039', 'EMP-040'), ('EMP-040', 'EMP-038')):
        p = client.get(f'/api/employees/{code}', headers=hr).json()
        assert p['backup']['emp_code'] == backup and p['reports_to'] == {'emp_code': None, 'full_name': None, 'label': VACANT_036}
    # HRMS sends the new Coordinator from onboarding and moves Reports To
    r = client.post('/api/demo/hrms/changesets/new-coordinator-c02', headers=hr)
    assert r.status_code == 200
    new = db.get(Employee, 'EMP-073')
    assert new.status == 'Active' and new.designation_code == 'DES-COOR' and new.org_code == 'C02'
    chart = _chart(client, hr, 'C02', 'DEP-ACA')
    assert not [n for n, _ in walk(chart['roots']) if n['kind'] == 'vacancy']
    assert [n['emp_code'] for n in chart['roots']] == ['EMP-073']
    assert {c['emp_code'] for c in chart['roots'][0]['children']} == {'EMP-038', 'EMP-039', 'EMP-040'}
    assert chart['roots'][0]['direct_report_count'] == 3
    # creating the new Coordinator's account is a separate step of Corporate HR in 8.3
    acc = client.post('/api/accounts', json={'emp_code': 'EMP-073', 'manual_roles': [], 'campuses': []}, headers=hr).json()
    # L1 at once (his 3 teachers have goal sheets); Employee only when he gets a goal sheet (INC-5 real rule, design 04
    # §3): on 01/01/2026 C02 has not given 2026 goals yet, so the first Apply of C02 will give him one.
    assert acc['status'] == 'Active' and acc['roles'] == ['L1']
    me = client.get('/api/auth/me', headers=login(client, acc['username'])).json()
    assert me['emp_code'] == 'EMP-073'


@pytest.mark.br('BR-30.1')
def test_inactive_never_on_chart_and_vacancy_without_usable_backup(client):
    """EMP-002 leaves: backup is the CEO without an account, so nobody can act (TS-33.3 is INC-7); the chart says so."""
    hr = login(client, USERS['CHR'])
    assert client.post('/api/demo/hrms/changesets/emp002-leaves', headers=hr).status_code == 200
    hq = _chart(client, hr, 'HQ', 'DEP-MGT')
    assert people(hq) == {'EMP-001'}
    vacancy = hq['roots'][0]['children'][0]
    assert vacancy['kind'] == 'vacancy' and vacancy['label'] == 'Vị trí trống · Chưa có backup làm thay được'
    assert vacancy['backup'] == {'emp_code': 'EMP-001', 'full_name': 'Nguyễn Văn Hùng', 'usable': False}
    c01 = _chart(client, hr, 'C01')
    assert [n['emp_code'] for n in c01['roots']] == ['EMP-017']
    assert c01['roots'][0]['upline'] == 'Báo cáo cho: Vị trí trống · Chưa có backup làm thay được'
    overview = {u['org_code']: u for u in client.get('/api/org-units', headers=hr).json()['units']}
    assert overview['HQ']['active_count'] == 15


def test_hrms_mock_order_form_and_demo_mode(client, db, monkeypatch):
    hr = login(client, USERS['CHR'])
    r = client.post('/api/demo/hrms/changesets/new-coordinator-c02', headers=hr)
    assert r.status_code == 409 and r.json()['code'] == 'DEMO'                 # EMP-037 must have left first
    assert client.post('/api/demo/hrms/changesets/nope', headers=hr).status_code == 404
    bad = client.post('/api/demo/hrms/employee-change', json={'emp_code': 'EMP-036', 'reports_to': 'EMP-038'}, headers=hr)
    assert bad.status_code == 409 and bad.json()['code'] == 'DEMO'             # would make a Reports To loop
    ok = client.post('/api/demo/hrms/employee-change', json={'emp_code': 'EMP-040', 'reports_to': 'EMP-036'}, headers=hr)
    assert ok.status_code == 200 and db.get(Employee, 'EMP-040').reports_to == 'EMP-036'
    log = client.get('/api/demo/hrms/log', headers=hr).json()
    assert log[0]['field'] == 'reports_to' and log[0]['new_value'] == 'EMP-036' and log[0]['source'] == 'HRMS (giả lập)'
    sets = {s['id']: s for s in client.get('/api/demo/hrms/changesets', headers=hr).json()}
    assert set(sets) == {'emp037-leaves', 'new-coordinator-c02', 'emp002-leaves', 'teacher-a-c03', 'teacher-b-c03'}   # + TS-35.1 (INC-5)
    monkeypatch.setattr(settings, 'demo_mode', False)
    off = client.post('/api/demo/hrms/changesets/emp037-leaves', headers=hr)
    assert off.status_code == 403 and off.json()['code'] == 'DEMO'


def test_ts33_scenarios_run_real_steps(db):
    """Scenario steps (without reset; the rollback fixture undoes them): after both, the new Coordinator has an account."""
    from app.scenarios import inc1_org  # noqa: F401  (registers the INC-1 scenarios)
    steps = {s.code: s for s in registry.all_scenarios()}
    steps['S-TS33-REPLACED'].steps(db)
    assert db.get(UserAccount, USERS['L1_037']).status == 'Locked'
    new_acc = db.scalar(select(UserAccount).where(UserAccount.emp_code == 'EMP-073'))
    assert new_acc is not None and new_acc.status == 'Active'


@pytest.mark.req('DR-38')
@pytest.mark.br('BR-30.1')
def test_reports_to_of_a_leaver_named_for_hr_only_in_directory(client):
    """DR-38: in 7.2 Corporate HR / Campus HR see the L1 who left by name; everyone else, the chart and the panel
    keep the vacant position."""
    hr = login(client, USERS['CHR'])
    client.post('/api/demo/hrms/changesets/emp037-leaves', headers=hr)
    named = 'EMP-037 Hoàng Gia Huy (đã nghỉ) · Backup đang làm thay: Phạm Văn Toàn (EMP-036)'
    for who in ('CHR', 'CAHR_C02'):
        h = login(client, USERS[who])
        row = next(r for r in client.get('/api/employees', params={'org': 'C02'}, headers=h).json()['rows'] if r['emp_code'] == 'EMP-038')
        assert row['reports_to'] == {'emp_code': 'EMP-037', 'full_name': 'Hoàng Gia Huy', 'label': named}, who
        assert client.get('/api/employees/EMP-038', headers=h).json()['reports_to']['label'] == VACANT_036     # panel 7.1
    for who in ('L1_C02', 'EMP_C02'):
        h = login(client, USERS[who])
        row = next(r for r in client.get('/api/employees', headers=h).json()['rows'] if r['emp_code'] == 'EMP-038')
        assert row['reports_to'] == {'emp_code': None, 'full_name': None, 'label': VACANT_036}, who


@pytest.mark.br('BR-30.3')
@pytest.mark.req('TR-user_account.unlock_account>active')
def test_back_to_active_keeps_account_locked_until_hr_unlocks(client, db):
    """Interpretation 8 (PROGRESS): HRMS sets an employee Active again; the account stays Locked until Corporate HR
    unlocks it in 8.3."""
    hr = login(client, USERS['CHR'])
    target = USERS['L1_C02']
    client.post('/api/demo/hrms/employee-change', json={'emp_code': 'EMP-036', 'status': 'Inactive'}, headers=hr)
    r = client.post('/api/demo/hrms/employee-change', json={'emp_code': 'EMP-036', 'status': 'Active'}, headers=hr)
    assert r.status_code == 200 and r.json()['locked_accounts'] == []
    assert db.get(UserAccount, target).status == 'Locked'
    assert client.post('/api/auth/login', json={'username': target, 'password': settings.demo_password}).status_code == 401
    acc = next(a for a in client.get('/api/accounts', headers=hr).json() if a['username'] == target)
    assert 'unlock' in acc['allowed_actions']
    assert client.post(f'/api/accounts/{target}/unlock', headers=hr).json()['status'] == 'Active'
    assert client.post('/api/auth/login', json={'username': target, 'password': settings.demo_password}).status_code == 200


@pytest.mark.br('BR-30.1')
def test_leaver_without_reports_simply_disappears(client):
    """BR-30.1: a person who left and has nobody below is not drawn at all (no vacant box) and is not counted as a
    direct report of the L1 (CR-002 card; reviewer G4.1 recheck on CR-002, note in section 3)."""
    hr = login(client, USERS['CHR'])
    client.post('/api/demo/hrms/employee-change', json={'emp_code': 'EMP-040', 'status': 'Inactive'}, headers=hr)
    chart = _chart(client, hr, 'C02')
    assert 'EMP-040' not in people(chart)
    coordinator = next(n for n, _ in walk(chart['roots']) if n['emp_code'] == 'EMP-037')
    assert coordinator['direct_report_count'] == len(coordinator['children']) == 2     # EMP-038, EMP-039
    assert not [n for n, _ in walk(chart['roots']) if n['kind'] == 'vacancy']
    units = {u['org_code']: u for u in client.get('/api/org-units', headers=hr).json()['units']}
    assert units['C02']['active_count'] == 9            # v10 (CR-006): C02 has 10 people, one left
