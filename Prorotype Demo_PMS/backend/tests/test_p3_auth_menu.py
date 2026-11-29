"""P3: demo login, roles recomputed per request, menu per role (MN-x.y from spec/menu_access.yaml)."""
import json

import pytest
from sqlalchemy import select

from app.core.config import settings
from app.core.roles import roles_of
from app.data.access_tables import UserAccount
from app.data.org_tables import Employee
from tests.conftest import login

ALL_MN = ['MN-1.1', 'MN-2.1', 'MN-2.2', 'MN-3', 'MN-4', 'MN-5', 'MN-6', 'MN-7.1', 'MN-7.2', 'MN-8.1', 'MN-8.2', 'MN-8.3', 'MN-8.4']
# expected menus per single role, read from spec/menu_access.yaml by hand (Menu_Structure tables)
EXPECTED = {
    'CHR': ['MN-1.1', 'MN-2.1', 'MN-2.2', 'MN-3', 'MN-4', 'MN-7.1', 'MN-7.2', 'MN-8.1', 'MN-8.2', 'MN-8.3', 'MN-8.4'],
    'CAHR': ['MN-1.1', 'MN-2.1', 'MN-2.2', 'MN-3', 'MN-7.1', 'MN-7.2', 'MN-8.1', 'MN-8.2', 'MN-8.3', 'MN-8.4'],   # 8.3 CR-010, 8.4 CR-024
    'L1': ['MN-1.1', 'MN-3', 'MN-5', 'MN-7.1', 'MN-7.2', 'MN-8.4'],                   # 8.4 read only (v21, CR-024)
    'EMP': ['MN-1.1', 'MN-3', 'MN-6', 'MN-7.1', 'MN-7.2', 'MN-8.4'],
}
USERS = {   # one account per role combination, from xlsx User_Account
    'CHR': 'tuan.lm.003@growthgroup.demo',            # EMP-003 Corporate HR
    'L1': 'toan.pv.036@growthgroup.demo',             # EMP-036 Principal C02, L1 only (not appraised, DR-52)
    'EMP': 'quan.cm.022@growthgroup.demo',            # EMP-022 Employee
    'L1+EMP': 'thu.lt.020@growthgroup.demo',          # EMP-020 L1 Manager; Employee
    'CAHR+EMP': 'phuong.qt.027@growthgroup.demo',     # EMP-027 Campus HR; Employee
}


def _username(db, emp_code):
    return db.scalar(select(UserAccount.username).where(UserAccount.emp_code == emp_code))


def test_known_accounts_exist(db):
    for name, username in USERS.items():
        assert db.get(UserAccount, username) is not None, (name, username)


@pytest.mark.req('MN-1.1', 'MN-2.1', 'MN-2.2', 'MN-3', 'MN-4', 'MN-5', 'MN-6', 'MN-7.1', 'MN-7.2', 'MN-8.1', 'MN-8.2', 'MN-8.3', 'MN-8.4')
@pytest.mark.parametrize('who, roles', [('CHR', {'CHR'}), ('L1', {'L1'}), ('EMP', {'EMP'}), ('L1+EMP', {'L1', 'EMP'}), ('CAHR+EMP', {'CAHR', 'EMP'})])
def test_menu_per_role(client, who, roles):
    h = login(client, USERS[who])
    me = client.get('/api/auth/me', headers=h).json()
    assert set(me['roles']) == roles
    expected = sorted({m for r in roles for m in EXPECTED[r]}, key=ALL_MN.index)
    assert [m['id'] for m in me['menu']] == expected


def test_roles_match_xlsx_column_for_all_56_accounts(db):
    """Interim rule (design 04 §3) must give the 'Role trong PMS' column of User_Account; the column is only the answer key."""
    raw = json.loads((settings.spec_dir / 'raw' / 'xlsx_User_Account.json').read_text(encoding='utf-8'))
    short = {'Corporate HR': 'CHR', 'Campus HR': 'CAHR', 'L1 Manager': 'L1', 'Employee': 'EMP'}
    want = {r['cells'][0].lower(): frozenset(short[p.strip()] for p in r['cells'][5].split(';') if p.strip()) for r in raw if '@' in r['key']}
    got = {a.username: roles_of(db, a) for a in db.scalars(select(UserAccount))}
    assert len(got) == 62 and got == want      # v10 (CR-006): 6 Campus HR added


def test_login_rules(client, db):
    """Login mechanics of P3. BR-30.2 itself is covered by INC-1 tests (owner INC-1)."""
    assert client.post('/api/auth/login', json={'username': USERS['EMP'], 'password': 'wrong'}).status_code == 401
    no_account = {'username': 'hung.nv.001@growthgroup.demo', 'password': settings.demo_password}   # EMP-001 has no account
    assert client.post('/api/auth/login', json=no_account).status_code == 401
    h = login(client, USERS['EMP'])
    assert client.get('/api/auth/me', headers=h).status_code == 200
    db.get(UserAccount, USERS['EMP']).status = 'Locked'                   # old token stops working at once
    db.flush()
    r = client.get('/api/auth/me', headers=h)
    assert r.status_code == 401 and r.json()['code'] == 'AUTH'


def test_inactive_employee_cannot_use_the_system(client, db):
    h = login(client, USERS['L1+EMP'])
    db.get(Employee, 'EMP-020').status = 'Inactive'
    db.flush()
    assert client.get('/api/auth/me', headers=h).status_code == 401


def test_errors_have_codes(client):
    assert client.get('/api/auth/me').json()['code'] == 'AUTH'
    r = client.post('/api/auth/login', json={'username': 1})
    assert r.status_code == 422 and r.json()['code'] == 'VALIDATION'
