"""INC-1 menu 7.2 Employee Directory: campus scope (PM-02), people who left only for HR (DR-37), filters."""
import pytest
from sqlalchemy import select

from app.data.org_tables import Employee
from tests.conftest import login
from tests.inc1_helpers import USERS


def _rows(client, h, **params):
    r = client.get('/api/employees', params=params, headers=h)
    assert r.status_code == 200, r.text
    return r.json()


@pytest.mark.req('PM-02')
def test_directory_rows_follow_campus_scope(client, db):
    c02 = set(db.scalars(select(Employee.emp_code).where(Employee.org_code == 'C02')))
    for who in ('CAHR_C02', 'L1_C02', 'EMP_C02'):
        assert {r['emp_code'] for r in _rows(client, login(client, USERS[who]))['rows']} == c02, who
    assert len(_rows(client, login(client, USERS['CHR']))['rows']) == 78


@pytest.mark.req('DR-37', 'PM-02')
def test_people_who_left_are_visible_to_hr_only(client, db):
    db.get(Employee, 'EMP-039').status = 'Inactive'
    db.flush()
    for who in ('CHR', 'CAHR_C02'):
        h = login(client, USERS[who])
        default = _rows(client, h)
        assert default['can_see_inactive'] is True
        assert 'EMP-039' not in {r['emp_code'] for r in default['rows']}           # default: Active only
        gone = _rows(client, h, status='Inactive')['rows']
        assert [r['emp_code'] for r in gone] == ['EMP-039'] and gone[0]['status'] == 'Inactive'
        assert 'EMP-039' in {r['emp_code'] for r in _rows(client, h, status='all')['rows']}
        assert client.get('/api/employees/EMP-039', headers=h).status_code == 200
    for who in ('L1_C02', 'EMP_C02'):
        h = login(client, USERS[who])
        body = _rows(client, h, status='Inactive')
        assert body['can_see_inactive'] is False and body['rows'] == []
        assert 'EMP-039' not in {r['emp_code'] for r in _rows(client, h, status='all')['rows']}
        assert client.get('/api/employees/EMP-039', headers=h).status_code == 403


def test_directory_filters_and_hrms_fields(client):
    h = login(client, USERS['CHR'])
    assert len(_rows(client, h, has_account='false')['rows']) == 16
    assert len(_rows(client, h, has_account='true')['rows']) == 62
    teachers = _rows(client, h, designation='DES-TCH')['rows']
    assert len(teachers) == 6 and {r['designation_code'] for r in teachers} == {'DES-TCH'}
    aca = _rows(client, h, org='C01', dept='DEP-ACA', category='Academic')['rows']
    assert len(aca) == 7
    acc = next(r for r in _rows(client, h, org='C02')['rows'] if r['emp_code'] == 'EMP-043')
    assert acc['functional_manager']['emp_code'] == 'EMP-015' and acc['reports_to']['emp_code'] == 'EMP-036'
    assert acc['has_account'] is False and acc['work_email'] == 'tran.bb.043@growthgroup.demo'


@pytest.mark.req('PM-02', 'PM-03')
def test_account_fields_only_for_who_manages_accounts(client):
    """Account data is 8.3's (PM-03): 7.2 rows carry it, and accept the has_account filter, only for Corporate HR and,
    since CR-010 (DR-46), Campus HR on his campus (BUG after reviewer CR008_1, finding 7). EMP-017's account is Active."""
    chr_rows = _rows(client, login(client, USERS['CHR']))['rows']
    assert next(r for r in chr_rows if r['emp_code'] == 'EMP-017')['account_status'] == 'Active'
    cahr = _rows(client, login(client, USERS['CAHR_C02']))['rows']
    assert cahr and all(r['org_code'] == 'C02' and r['has_account'] is not None for r in cahr)
    for who in ('L1_C02', 'EMP_C02'):
        h = login(client, USERS[who])
        rows = _rows(client, h)['rows']
        assert rows and all(r['has_account'] is None and r['account_status'] is None for r in rows), who
        assert client.get('/api/employees', params={'has_account': 'false'}, headers=h).status_code == 403, who
