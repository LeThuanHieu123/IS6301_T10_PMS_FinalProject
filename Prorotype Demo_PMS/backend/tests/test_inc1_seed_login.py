"""INC-1: seed (AC-1), category from designation (BR-31.1), who can log in (AC-2, BR-30.2, TS-16.1),
account without any role (AC-12, DR-32)."""
import pytest
from sqlalchemy import select

from app.core.config import settings
from app.data.access_tables import UserAccount, UserAccountRole
from app.data.org_tables import Designation, Employee
from app.data.seed.loader import count_l0
from tests.conftest import login
from tests.inc1_helpers import USERS, raw_employees


def _try(client, username):
    return client.post('/api/auth/login', json={'username': username, 'password': settings.demo_password})


def test_seed_counts_match_xlsx_v93(db):
    assert count_l0(db) == {'org_unit': 7, 'department': 9, 'designation': 40, 'employee': 78, 'user_account': 62}   # v10 (CR-006); v20 (CR-023)


@pytest.mark.req('DR-39')
def test_hq_only_designations_are_not_pms_eligible(db):
    """v9.5 (docx mục 8 dòng 53): the HQ-only designations are PMS eligible = N, like the CEO. v10 (CR-006): 49 appraisees
    (6 Campus HR added). v20 (CR-023): 8 HQ-only designations (2 new Directors), Principal and Vice Principal N too (DR-52):
    43 appraisees."""
    hq_only = ['DES-DACA', 'DES-HRD', 'DES-DOPS', 'DES-DMKT', 'DES-CHRM', 'DES-CHRE', 'DES-FC', 'DES-FINS']
    assert [db.get(Designation, code).pms_eligible for code in hq_only] == ['N'] * 8
    not_eligible = set(db.scalars(select(Designation.designation_code).where(Designation.pms_eligible == 'N')))
    assert not_eligible == set(hq_only) | {'DES-CEO', 'DES-PRIN', 'DES-VP'}
    eligible = select(Designation.designation_code).where(Designation.pms_eligible == 'Y')
    appraisees = db.scalars(select(UserAccount.emp_code).join(Employee, Employee.emp_code == UserAccount.emp_code)
                            .where(Employee.designation_code.in_(eligible))).all()
    assert len(appraisees) == 43


@pytest.mark.req('DR-40')
def test_two_or_three_campus_hr_per_campus(db):
    """v10 (CR-006, docx mục 8 dòng 60): C01 has 3 Campus HR, C02 - C05 have 2. The added ones (EMP-074 - EMP-079) report to the
    Principal like the first Campus HR, and the 72 older employees keep their codes (EMP-073 stays free for the HRMS demo scenario)."""
    rows = db.execute(select(Employee.org_code, Employee.emp_code, Employee.reports_to)
                      .join(UserAccount, UserAccount.emp_code == Employee.emp_code)
                      .join(UserAccountRole, UserAccountRole.username == UserAccount.username)
                      .where(UserAccountRole.role_code == 'ROLE-CAHR')).all()
    per_campus = {}
    for org, code, _ in rows:
        per_campus.setdefault(org, []).append(code)
    assert {k: len(v) for k, v in per_campus.items()} == {'C01': 3, 'C02': 2, 'C03': 2, 'C04': 2, 'C05': 2}
    added = {code: (org, l1) for org, code, l1 in rows if code >= 'EMP-074'}
    assert sorted(added) == [f'EMP-0{n}' for n in range(74, 80)]
    first = {org: next(l1 for o, c, l1 in rows if o == org and c < 'EMP-074') for org in per_campus}
    assert all(l1 == first[org] for org, l1 in added.values())        # same L1 (Principal) as the first Campus HR
    assert db.get(Employee, 'EMP-072') is not None and db.get(Employee, 'EMP-027').full_name == 'Quách Thị Phương'


@pytest.mark.br('BR-31.1')
def test_category_comes_from_designation(client, db):
    """Employee has no category column: the directory shows the designation's category, equal to the xlsx column."""
    assert 'employee_category' not in Employee.__table__.columns
    rows = client.get('/api/employees', params={'status': 'all'}, headers=login(client, USERS['CHR'])).json()['rows']
    sheet = {c[0]: c[6] for c in raw_employees()}
    assert len(rows) == 78           # v10 (CR-006)
    for r in rows:
        des = db.get(Designation, db.get(Employee, r['emp_code']).designation_code)
        assert r['category'] == des.employee_category == sheet[r['emp_code']], r['emp_code']


@pytest.mark.br('BR-30.2')
@pytest.mark.ts('TS-16.1')
def test_only_employees_with_active_account_log_in(client, db):
    accounts = list(db.scalars(select(UserAccount)))
    assert len(accounts) == 62           # v10 (CR-006)
    assert all(_try(client, a.username).status_code == 200 for a in accounts)
    with_account = {a.emp_code for a in accounts}
    without = [e for e in db.scalars(select(Employee)) if e.emp_code not in with_account]
    assert len(without) == 16
    for e in without:                                  # person without account tries to log in (TS-16.1)
        r = _try(client, e.work_email)
        assert r.status_code == 401 and r.json()['code'] == 'AUTH', e.emp_code
    db.get(UserAccount, USERS['EMP_C01']).status = 'Locked'
    db.flush()
    assert _try(client, USERS['EMP_C01']).status_code == 401


@pytest.mark.req('DR-32')
def test_account_without_role_sees_1_1_and_7_1_overview_only(client):
    """AC-12: Corporate HR removes the CHR role of an HQ account in 8.3; that account keeps 1.1 and the 7.1 overview."""
    chr_h = login(client, USERS['CHR'])
    r = client.patch(f'/api/accounts/{USERS["NO_ROLE"]}', json={'manual_roles': [], 'campuses': []}, headers=chr_h)
    assert r.status_code == 200 and r.json()['roles'] == []
    h = login(client, USERS['NO_ROLE'])
    me = client.get('/api/auth/me', headers=h).json()
    assert me['roles'] == [] and [m['id'] for m in me['menu']] == ['MN-1.1', 'MN-7.1']
    overview = client.get('/api/org-units', headers=h)
    assert overview.status_code == 200
    units = overview.json()['units']
    assert len(units) == 7 and all(d['allowed_actions'] == [] for u in units for d in u['departments'])
    assert all(not u['allowed_actions'] for u in units)
    for url, params in [('/api/org-chart', {'org': 'HQ', 'dept': 'DEP-HR'}), ('/api/employees', {}),
                        ('/api/employees/EMP-004', {}), ('/api/designations', {}), ('/api/departments', {})]:
        res = client.get(url, params=params, headers=h)
        assert res.status_code == 403 and res.json()['code'] == 'PM-02', url
