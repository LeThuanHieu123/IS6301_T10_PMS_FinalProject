"""INC-1 menu 8.3 Access Management (PM-03, TR User Account) and the PMS eligible flag of 7.1 (PM-40)."""
import pytest
from sqlalchemy import select

from app.core.config import settings
from app.data.access_tables import UserAccount
from app.data.org_tables import Designation, Employee
from app.data.system_tables import AuditLog
from tests.conftest import login
from tests.inc1_helpers import USERS


def _audit(db, key, event):
    return db.scalars(select(AuditLog).where(AuditLog.entity == 'User Account', AuditLog.entity_key == key,
                                             AuditLog.event == event)).all()


@pytest.mark.req('PM-03', 'PM-40')
@pytest.mark.parametrize('who', ['L1_C02', 'EMP_C01', 'DIR_HQ'])
def test_only_hr_reaches_access_management(client, who):
    """Campus HR reaches 8.3 since CR-010 (DR-46, test_inc1_cr010_campus_hr_access.py); L1 and Employee never."""
    h = login(client, USERS[who])
    calls = [('get', '/api/accounts', None), ('get', '/api/roles/scopes', None),
             ('post', '/api/accounts', {'emp_code': 'EMP-042', 'manual_roles': [], 'campuses': []}),
             ('patch', f'/api/accounts/{USERS["EMP_C01"]}', {'manual_roles': [], 'campuses': []}),
             ('post', f'/api/accounts/{USERS["EMP_C01"]}/lock', None),
             ('post', f'/api/accounts/{USERS["EMP_C01"]}/unlock', None)]
    for method, url, body in calls:
        r = getattr(client, method)(url, headers=h, **({'json': body} if body is not None else {}))
        assert r.status_code == 403 and r.json()['code'] == 'PM-03', (who, url)
    r = client.patch('/api/designations/DES-NURSE/pms-eligible', json={'pms_eligible': 'N'}, headers=h)
    assert r.status_code == 403 and r.json()['code'] == 'PM-40'


@pytest.mark.req('PM-03', 'TR-user_account.create_account>active')
def test_corporate_hr_creates_an_account(client, db):
    h = login(client, USERS['CHR'])
    r = client.post('/api/accounts', json={'emp_code': 'EMP-042', 'manual_roles': [], 'campuses': []}, headers=h)
    assert r.status_code == 200, r.text
    acc = r.json()
    assert acc['username'] == 'thang.dh.042@growthgroup.demo' and acc['status'] == 'Active'
    # Employee role is derived (design 04 §3). INC-5 real rule: a goal sheet in the latest cycle of the campus that has
    # goal sheets; on 01/01/2026 C02 has not given 2026 goals and EMP-042 had no account in 2025, so no role yet. With a
    # goal sheet the role comes (test_inc5_roles, TS-35.1).
    assert acc['roles'] == []
    assert len(_audit(db, acc['username'], 'create_account')) == 1
    assert client.post('/api/auth/login', json={'username': acc['username'], 'password': settings.demo_password}).status_code == 200
    again = client.post('/api/accounts', json={'emp_code': 'EMP-042', 'manual_roles': [], 'campuses': []}, headers=h)
    assert again.status_code == 409 and again.json()['code'] == 'BR-30.2'
    db.get(Employee, 'EMP-043').status = 'Inactive'
    db.flush()
    gone = client.post('/api/accounts', json={'emp_code': 'EMP-043', 'manual_roles': [], 'campuses': []}, headers=h)
    assert gone.status_code == 409 and gone.json()['code'] == 'BR-30.2'


@pytest.mark.req('PM-03')
@pytest.mark.br('BR-12.1')
def test_assign_roles_and_campus(client):
    h = login(client, USERS['CHR'])
    accounts = {a['username']: a for a in client.get('/api/accounts', headers=h).json()}
    assert len(accounts) == 62           # v10 (CR-006)
    assert accounts[USERS['CHR_C02']]['campuses'] == ['C02'] and accounts[USERS['CHR']]['campuses'] == ['C01', 'C02', 'C03', 'C04', 'C05']
    assert accounts[USERS['CAHR_C02']]['manual_roles'] == ['CAHR'] and accounts[USERS['CAHR_C02']]['roles'] == ['CAHR', 'EMP']
    r = client.patch(f'/api/accounts/{USERS["CHR_C02"]}', json={'manual_roles': ['CHR'], 'campuses': ['C02', 'C04']}, headers=h)
    assert r.status_code == 200 and r.json()['campuses'] == ['C02', 'C04']
    bad = client.patch(f'/api/accounts/{USERS["CHR_C02"]}', json={'manual_roles': ['L1'], 'campuses': []}, headers=h)
    assert bad.status_code == 422                       # L1 / Employee are assigned by the system only
    nocampus = client.patch(f'/api/accounts/{USERS["CAHR_C02"]}', json={'manual_roles': ['CAHR'], 'campuses': ['C01']}, headers=h)
    assert nocampus.status_code == 422                  # campus phụ trách is for Corporate HR only


@pytest.mark.req('TR-user_account.lock_account>locked', 'TR-user_account.unlock_account>active')
def test_lock_and_unlock_by_corporate_hr(client, db):
    h = login(client, USERS['CHR'])
    target = USERS['EMP_C02']
    r = client.post(f'/api/accounts/{target}/lock', headers=h)
    assert r.status_code == 200 and r.json()['status'] == 'Locked'
    assert {'unlock', 'edit_roles'} <= set(r.json()['allowed_actions']) and 'lock' not in r.json()['allowed_actions']
    assert client.post('/api/auth/login', json={'username': target, 'password': settings.demo_password}).status_code == 401
    assert client.post(f'/api/accounts/{target}/lock', headers=h).json()['code'] == 'TR'
    r = client.post(f'/api/accounts/{target}/unlock', headers=h)
    assert r.status_code == 200 and r.json()['status'] == 'Active'
    assert 'lock' in r.json()['allowed_actions'] and 'unlock' not in r.json()['allowed_actions']
    assert client.post('/api/auth/login', json={'username': target, 'password': settings.demo_password}).status_code == 200
    assert len(_audit(db, target, 'lock_account')) == 1 and len(_audit(db, target, 'unlock_account')) == 1


@pytest.mark.br('BR-30.3')
@pytest.mark.req('TR-user_account.unlock_account>active')
def test_unlock_refused_when_employee_left(client, db):
    h = login(client, USERS['CHR'])
    r = client.post('/api/demo/hrms/employee-change', json={'emp_code': 'EMP-040', 'status': 'Inactive'}, headers=h)
    assert r.status_code == 200 and r.json()['locked_accounts'] == [USERS['EMP_C02']]
    acc = next(a for a in client.get('/api/accounts', headers=h).json() if a['username'] == USERS['EMP_C02'])
    assert acc['status'] == 'Locked' and 'unlock' not in acc['allowed_actions']
    res = client.post(f'/api/accounts/{USERS["EMP_C02"]}/unlock', headers=h)
    assert res.status_code == 409 and res.json()['code'] == 'BR-30.2'
    assert db.get(UserAccount, USERS['EMP_C02']).status == 'Locked'


@pytest.mark.req('PM-40')
def test_pms_eligible_flag_only_by_corporate_hr(client, db):
    h = login(client, USERS['CHR'])
    rows = {d['designation_code']: d for d in client.get('/api/designations', headers=h).json()}
    assert len(rows) == 40 and rows['DES-NURSE']['allowed_actions'] == ['set_pms_eligible']            # v20 (CR-023): 40
    r = client.patch('/api/designations/DES-NURSE/pms-eligible', json={'pms_eligible': 'N'}, headers=h)
    assert r.status_code == 200 and r.json()['pms_eligible'] == 'N'
    assert db.get(Designation, 'DES-NURSE').pms_eligible == 'N'
    assert db.scalars(select(AuditLog).where(AuditLog.entity == 'Designation', AuditLog.entity_key == 'DES-NURSE')).one().to_status == 'N'
    cahr = {d['designation_code']: d for d in client.get('/api/designations', headers=login(client, USERS['CAHR_C02'])).json()}
    assert cahr['DES-NURSE']['allowed_actions'] == [] and cahr['DES-NURSE']['pms_eligible'] == 'N'


@pytest.mark.req('PM-03')
def test_role_scopes_are_fixed_and_readable(client):
    body = client.get('/api/roles/scopes', headers=login(client, USERS['CHR'])).json()
    roles = {r['code']: r for r in body['roles']}
    assert set(roles) == {'CHR', 'CAHR', 'L1', 'EMP'}
    assert roles['CHR']['assigned'] == 'manual' and roles['L1']['assigned'] == 'auto' and roles['EMP']['assigned'] == 'auto'
    pm02 = next(p for p in body['permissions'] if p['id'] == 'PM-02')
    assert pm02['cells']['CAHR'] == 'R/campus cả người đã nghỉ'
