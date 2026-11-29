"""INC-1 after review G4.1 (decision 0008, Q2 / AC-13): technical stops in 8.3 so that Corporate HR cannot lock
everyone out. Each stop: the button is hidden (allowed_actions) and the API refuses (409 DEC-0008)."""
import pytest
from sqlalchemy import select

from app.data.access_tables import Role, UserAccount, UserAccountRole
from app.data.org_tables import Employee
from app.services.access import guards
from tests.conftest import login
from tests.inc1_helpers import USERS


def _row(client, h, username):
    return next(a for a in client.get('/api/accounts', headers=h).json() if a['username'] == username)


def _patch(client, h, username, roles, campuses=()):
    return client.patch(f'/api/accounts/{username}', json={'manual_roles': roles, 'campuses': list(campuses)}, headers=h)


@pytest.mark.req('PM-03')
def test_corporate_hr_cannot_lock_himself(client):
    h = login(client, USERS['CHR'])
    me = _row(client, h, USERS['CHR'])
    assert 'lock' not in me['allowed_actions'] and 'remove_chr' not in me['allowed_actions']
    r = client.post(f'/api/accounts/{USERS["CHR"]}/lock', headers=h)
    assert r.status_code == 409 and r.json()['code'] == 'DEC-0008'
    assert 'lock' in _row(client, h, USERS['CHR_C02'])['allowed_actions']          # other accounts: still allowed


@pytest.mark.req('PM-03')
def test_corporate_hr_cannot_drop_his_own_chr_role(client):
    h = login(client, USERS['CHR'])
    r = _patch(client, h, USERS['CHR'], [])
    assert r.status_code == 409 and r.json()['code'] == 'DEC-0008'
    ok = _patch(client, h, USERS['CHR'], ['CHR'], ['C01', 'C02'])                   # changing own campuses is fine
    assert ok.status_code == 200 and ok.json()['campuses'] == ['C01', 'C02']
    other = _patch(client, h, USERS['CHR_C02'], [])                                 # dropping someone else's: fine
    assert other.status_code == 200 and other.json()['manual_roles'] == []


@pytest.mark.req('PM-03')
def test_last_active_corporate_hr_keeps_the_role(client, db):
    """(b) Over HTTP the actor is always an Active Corporate HR, so the last one can only be the actor himself (stop a);
    the guard is therefore also checked directly. Only EMP-003 and EMP-007 keep CHR; EMP-007 leaves (HRMS)."""
    chr_code = db.scalar(select(Role.role_code).where(Role.short == 'CHR'))
    for r in db.scalars(select(UserAccountRole).where(UserAccountRole.role_code == chr_code)):
        if r.username not in (USERS['CHR'], USERS['CHR_C02']):
            db.delete(r)
    db.flush()
    acc = db.get(UserAccount, USERS['CHR'])
    assert guards.last_chr_block(db, acc) is None                     # EMP-007 is still an Active Corporate HR
    db.get(Employee, 'EMP-007').status = 'Inactive'
    db.flush()
    assert guards.last_chr_block(db, acc)[0] == 'DEC-0008'
    h = login(client, USERS['CHR'])
    assert 'remove_chr' not in _row(client, h, USERS['CHR'])['allowed_actions']
    r = _patch(client, h, USERS['CHR'], [])
    assert r.status_code == 409 and r.json()['code'] == 'DEC-0008'


@pytest.mark.req('PM-03')
def test_campus_hr_role_only_for_people_of_a_campus(client):
    h = login(client, USERS['CHR'])
    hq = _row(client, h, USERS['DIR_HQ'])
    assert 'assign_cahr' not in hq['allowed_actions']
    r = _patch(client, h, USERS['DIR_HQ'], ['CAHR'])
    assert r.status_code == 409 and r.json()['code'] == 'DEC-0008'
    campus = _row(client, h, USERS['EMP_C02'])
    assert 'assign_cahr' in campus['allowed_actions']
    assert _patch(client, h, USERS['EMP_C02'], ['CAHR']).json()['roles'] == ['CAHR', 'EMP']
    new = client.post('/api/accounts', json={'emp_code': 'EMP-001', 'manual_roles': ['CAHR'], 'campuses': []}, headers=h)
    assert new.status_code == 409 and new.json()['code'] == 'DEC-0008'               # CEO at the company level
