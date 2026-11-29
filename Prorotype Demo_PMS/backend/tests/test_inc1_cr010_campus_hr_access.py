"""CR-010 (docx / xlsx v14, DR-46): Campus HR manages the accounts of his campus in 8.3 (PM-03 Campus HR C R U / campus):
create, Campus HR role, lock / unlock; not the accounts of Corporate HR and senior staff, never the Corporate HR role,
never his own roles."""
import pytest
from sqlalchemy import delete, select

from app.data.access_tables import UserAccount, UserAccountRole
from app.data.org_tables import Employee
from app.data.system_tables import AuditLog
from app.services.access import guards
from tests.conftest import login
from tests.inc1_helpers import USERS

PRINCIPAL_C01 = 'kim.dt.017@growthgroup.demo'       # EMP-017 Principal C01 (senior staff)
ADMIN_C01 = 'duc.tm.028@growthgroup.demo'           # EMP-028 Manager, Admin C01 (not senior)


def _roles(db, username, event):
    return [a.actor_role for a in db.scalars(select(AuditLog).where(AuditLog.entity == 'User Account',
                                                                    AuditLog.entity_key == username, AuditLog.event == event))]


def _body(roles=(), campuses=()):
    return {'manual_roles': list(roles), 'campuses': list(campuses)}


@pytest.mark.br('DR-46')
@pytest.mark.req('PM-03', 'TR-user_account.lock_account>locked', 'TR-user_account.unlock_account>active')
def test_campus_hr_manages_the_accounts_of_his_campus_only(client, db):
    h = login(client, USERS['CAHR_C01'])
    rows = client.get('/api/accounts', headers=h).json()
    c01 = db.scalars(select(UserAccount.username).join(Employee, Employee.emp_code == UserAccount.emp_code)
                     .where(Employee.org_code == 'C01')).all()
    assert {r['username'] for r in rows} == set(c01) and all(r['org_code'] == 'C01' for r in rows)
    teacher = USERS['EMP_C01']
    assert client.post(f'/api/accounts/{teacher}/lock', headers=h).json()['status'] == 'Locked'
    assert client.post(f'/api/accounts/{teacher}/unlock', headers=h).json()['status'] == 'Active'
    assert _roles(db, teacher, 'lock_account') == ['CAHR'] and _roles(db, teacher, 'unlock_account') == ['CAHR']
    given = client.patch(f'/api/accounts/{ADMIN_C01}', json=_body(['CAHR']), headers=h).json()
    assert given['manual_roles'] == ['CAHR'] and 'CAHR' in given['roles']
    assert client.patch(f'/api/accounts/{ADMIN_C01}', json=_body(), headers=h).json()['manual_roles'] == []
    other = client.post(f'/api/accounts/{USERS["EMP_C02"]}/lock', headers=h)
    assert other.status_code == 403 and other.json()['code'] == 'PM-03'                  # C02 is not his campus
    assert client.post(f'/api/accounts/{USERS["CHR"]}/lock', headers=h).status_code == 403
    r = client.patch('/api/designations/DES-NURSE/pms-eligible', json={'pms_eligible': 'N'}, headers=h)
    assert r.status_code == 403 and r.json()['code'] == 'PM-40'                          # PMS eligible stays Corporate HR


@pytest.mark.br('DR-46')
@pytest.mark.req('PM-03')
def test_senior_staff_and_corporate_hr_are_left_to_corporate_hr(client, db):
    h = login(client, USERS['CAHR_C01'])
    rows = {r['username']: r for r in client.get('/api/accounts', headers=h).json()}
    principal = rows[PRINCIPAL_C01]
    assert not {'edit_roles', 'lock'} & set(principal['allowed_actions']) and 'cấp cao' in principal['protected']
    assert rows[USERS['EMP_C01']]['protected'] is None and 'lock' in rows[USERS['EMP_C01']]['allowed_actions']
    for call in (client.post(f'/api/accounts/{PRINCIPAL_C01}/lock', headers=h),
                 client.patch(f'/api/accounts/{PRINCIPAL_C01}', json=_body(), headers=h)):
        assert call.status_code == 409 and call.json()['code'] == 'DR-46'
    hc = login(client, USERS['CHR'])
    assert client.post(f'/api/accounts/{PRINCIPAL_C01}/lock', headers=hc).json()['status'] == 'Locked'
    blocked = client.post(f'/api/accounts/{PRINCIPAL_C01}/unlock', headers=h)
    assert blocked.status_code == 409 and blocked.json()['code'] == 'DR-46'             # "khóa" covers unlock too
    chr_acc = db.get(UserAccount, USERS['CHR'])
    assert guards.campus_hr_block(db, 'CAHR', chr_acc)[0] == 'DR-46' and guards.campus_hr_block(db, 'CHR', chr_acc) is None


@pytest.mark.br('DR-46')
@pytest.mark.req('PM-03')
def test_campus_hr_never_gives_corporate_hr_nor_edits_himself(client):
    h = login(client, USERS['CAHR_C01'])
    up = client.patch(f'/api/accounts/{USERS["EMP_C01"]}', json=_body(['CHR'], ['C01']), headers=h)
    assert up.status_code == 409 and up.json()['code'] == 'DR-46'
    rows = {r['username']: r for r in client.get('/api/accounts', headers=h).json()}
    assert 'assign_chr' not in rows[USERS['EMP_C01']]['allowed_actions']
    assert not {'edit_roles', 'lock'} & set(rows[USERS['CAHR_C01']]['allowed_actions'])
    assert client.post(f'/api/accounts/{USERS["CAHR_C01"]}/lock', headers=h).json()['code'] == 'DEC-0008'
    drop = client.patch(f'/api/accounts/{USERS["CAHR_C01"]}', json=_body(), headers=h)
    assert drop.status_code == 409 and drop.json()['code'] == 'DEC-0008'
    hc = login(client, USERS['CHR'])
    chr_rows = {r['username']: r for r in client.get('/api/accounts', headers=hc).json()}
    assert 'assign_chr' in chr_rows[USERS['EMP_C01']]['allowed_actions']


@pytest.mark.br('DR-46')
@pytest.mark.req('PM-03', 'TR-user_account.create_account>active')
def test_campus_hr_creates_accounts_of_his_campus(client, db):
    h1, h2 = login(client, USERS['CAHR_C01']), login(client, USERS['CAHR_C02'])
    assert db.get(Employee, 'EMP-042').org_code == 'C02'
    out = client.post('/api/accounts', json={'emp_code': 'EMP-042', **_body()}, headers=h1)
    assert out.status_code == 403 and out.json()['code'] == 'PM-03'
    new = client.post('/api/accounts', json={'emp_code': 'EMP-042', **_body()}, headers=h2).json()
    assert new['status'] == 'Active' and _roles(db, new['username'], 'create_account') == ['CAHR']
    chr_role = client.post('/api/accounts', json={'emp_code': 'EMP-043', **_body(['CHR'])}, headers=h2)
    assert chr_role.status_code == 409 and chr_role.json()['code'] == 'DR-46'
    vp = db.scalar(select(UserAccount).where(UserAccount.emp_code == 'EMP-018'))      # Vice Principal C01, account removed
    db.execute(delete(UserAccountRole).where(UserAccountRole.username == vp.username))
    db.execute(delete(AuditLog).where(AuditLog.entity == 'User Account', AuditLog.entity_key == vp.username))
    db.delete(vp)
    db.flush()
    senior = client.post('/api/accounts', json={'emp_code': 'EMP-018', **_body(['CAHR'])}, headers=h1)
    assert senior.status_code == 409 and senior.json()['code'] == 'DR-46'
    plain = client.post('/api/accounts', json={'emp_code': 'EMP-018', **_body()}, headers=h1).json()
    assert plain['status'] == 'Active' and plain['protected'] is not None                # created, then left to Corporate HR
