"""INC-1 after review G4.1 (decision 0008, Q1): scope 'campus' = the viewer's unit along the Org Unit tree (BR-12).
HQ is the group office: people at HQ see HQ and every campus; people at a campus see their campus; L1 also sees his
direct reports (team, incl. the team he backs up, BR-45). L1 / Employee only see Active people (DR-37)."""
import pytest
from sqlalchemy import select

from app.core.context import Actor
from app.core.permissions import grants
from app.data.org_tables import Employee
from app.services.org.visibility import can_open_org, employee_condition
from tests.conftest import login
from tests.inc1_helpers import USERS

PRINCIPALS = ('EMP-017', 'EMP-036', 'EMP-045', 'EMP-055', 'EMP-064')
CAMPUSES = ('C01', 'C02', 'C03', 'C04', 'C05')


@pytest.mark.req('PM-01', 'PM-02')
def test_l1_at_hq_sees_his_principals_and_every_campus(db):
    """v20 (DR-52): the 5 Principals are not appraised, so EMP-002 has no L1 role any more; the rule of decision 0008 (HQ =
    group office) is checked on an actor with the L1 role at HQ, like the Employee case below."""
    actor = Actor(emp_code='EMP-002', roles=frozenset({'L1'}), username='x', org_code='HQ')
    found = grants(actor, 'PM-02', 'R')
    assert all(can_open_org(db, actor, org, found) for org in ('HQ', *CAMPUSES))
    seen = set(db.scalars(select(Employee.emp_code).where(employee_condition(db, actor, found))))
    assert set(PRINCIPALS) <= seen and len(seen) == 78
    assert {db.get(Employee, c).reports_to for c in PRINCIPALS} == {'EMP-002'}


@pytest.mark.req('PM-02', 'DR-37')
def test_hq_l1_still_sees_active_people_only(db):
    db.get(Employee, 'EMP-039').status = 'Inactive'
    db.flush()
    actor = Actor(emp_code='EMP-002', roles=frozenset({'L1'}), username='x', org_code='HQ')
    seen = set(db.scalars(select(Employee.emp_code).where(employee_condition(db, actor, grants(actor, 'PM-02', 'R')))))
    assert len(seen) == 77 and 'EMP-039' not in seen                  # v10 (CR-006): 78 - 1 leaver


@pytest.mark.req('PM-02')
def test_employee_at_hq_sees_every_campus_active_only(db):
    """No HQ account has the Employee role under the interim rule (design 04 §3), so the rule is checked on an actor."""
    actor = Actor(emp_code='EMP-005', roles=frozenset({'EMP'}), username='x', org_code='HQ')
    found = grants(actor, 'PM-02', 'R')
    assert all(can_open_org(db, actor, org, found) for org in ('HQ', *CAMPUSES))
    db.get(Employee, 'EMP-040').status = 'Inactive'
    db.flush()
    seen = set(db.scalars(select(Employee.emp_code).where(employee_condition(db, actor, found))))
    assert len(seen) == 77 and 'EMP-040' not in seen      # v10 (CR-006)
    campus_actor = Actor(emp_code='EMP-022', roles=frozenset({'EMP'}), username='y', org_code='C01')
    assert not can_open_org(db, campus_actor, 'HQ', grants(campus_actor, 'PM-02', 'R'))


@pytest.mark.req('PM-02')
def test_l1_at_campus_also_sees_a_direct_report_in_another_campus(client, db):
    """Constructed case: HRMS moves EMP-022 (C01 teacher) under EMP-036 (C02 Principal)."""
    db.get(Employee, 'EMP-022').reports_to = 'EMP-036'
    db.flush()
    h = login(client, USERS['L1_C02'])
    rows = {r['emp_code'] for r in client.get('/api/employees', headers=h).json()['rows']}
    assert 'EMP-022' in rows and 'EMP-021' not in rows          # his report only, not the rest of C01
    assert client.get('/api/employees/EMP-022', headers=h).status_code == 200
    assert client.get('/api/employees/EMP-021', headers=h).status_code == 403
    assert client.get('/api/org-chart', params={'org': 'C01'}, headers=h).status_code == 403   # would show all C01
    db.get(Employee, 'EMP-022').status = 'Inactive'
    db.flush()
    assert client.get('/api/employees/EMP-022', headers=h).status_code == 403                  # Active only


@pytest.mark.req('PM-02')
def test_people_at_a_campus_still_stop_at_their_campus(client):
    for who, other in (('CAHR_C02', 'C04'), ('EMP_C01', 'C02'), ('L1_C02', 'HQ')):
        h = login(client, USERS[who])
        assert client.get('/api/org-chart', params={'org': other}, headers=h).status_code == 403, who
        assert client.get('/api/employees', params={'org': other}, headers=h).status_code == 403, who
