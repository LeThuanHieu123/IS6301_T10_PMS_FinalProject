"""INC-1 menu 7.1: overview for everyone (PM-01), "Show details" and org chart by campus scope (PM-02, DR-01),
Corporate HR sees every campus (BR-12.1, TS-16.1), L1 = Reports To (BR-29.1), backup in the panel (BR-45.1)."""
import pytest
from sqlalchemy import select

from app.data.org_tables import Employee
from app.main import app
from tests.conftest import login
from tests.inc1_helpers import USERS, people, raw_employees, walk

CAMPUS_SIZE = {'HQ': 16, 'C01': 21, 'C02': 10}      # v10 (CR-006): C01 +2, C02 +1 Campus HR


@pytest.mark.req('PM-01')
@pytest.mark.parametrize('who', ['CHR', 'CAHR_C02', 'L1_C02', 'EMP_C01', 'DIR_HQ'])
def test_overview_of_whole_group_for_every_role(client, who):
    r = client.get('/api/org-units', headers=login(client, USERS[who]))
    assert r.status_code == 200
    units = {u['org_code']: u for u in r.json()['units']}
    assert set(units) == {'ORG-00', 'HQ', 'C01', 'C02', 'C03', 'C04', 'C05'}
    for org, n in CAMPUS_SIZE.items():
        assert units[org]['active_count'] == n
        assert sum(d['active_count'] for d in units[org]['departments']) == n
    assert units['ORG-00']['subtree_active_count'] == 78 and units['HQ']['subtree_active_count'] == 78
    assert len({d['dept_code'] for u in units.values() for d in u['departments']}) == 9
    assert 'Hoàng Gia Huy' not in r.text and 'EMP-037' not in r.text          # overview has no person


@pytest.mark.req('PM-02', 'DR-01')
def test_show_details_only_inside_own_campus(client):
    for who, own in [('CAHR_C02', 'C02'), ('L1_C02', 'C02'), ('EMP_C01', 'C01')]:
        h = login(client, USERS[who])
        units = client.get('/api/org-units', headers=h).json()['units']
        for u in units:
            want = ['show_details'] if u['org_code'] == own else []
            assert all(d['allowed_actions'] == want for d in u['departments']), (who, u['org_code'])
        other = 'C01' if own != 'C01' else 'C04'
        for params in ({'org': other, 'dept': 'DEP-ACA'}, {'org': other}):
            res = client.get('/api/org-chart', params=params, headers=h)
            assert res.status_code == 403 and res.json()['code'] == 'PM-02', (who, params)
        assert client.get('/api/employees', params={'org': other}, headers=h).status_code == 403


@pytest.mark.req('DR-01')
def test_show_details_opens_the_chart_of_that_department(client, db):
    h = login(client, USERS['CAHR_C01'])
    chart = client.get('/api/org-chart', params={'org': 'C01', 'dept': 'DEP-ACA'}, headers=h).json()
    want = set(db.scalars(select(Employee.emp_code).where(Employee.org_code == 'C01', Employee.dept_code == 'DEP-ACA')))
    assert chart['dept_code'] == 'DEP-ACA' and people(chart) == want and len(want) == 7
    for node, parent in walk(chart['roots']):
        if parent is not None:
            assert db.get(Employee, node['emp_code']).reports_to == parent['emp_code']
    roots = chart['roots']
    assert [n['emp_code'] for n in roots] == ['EMP-020', 'EMP-024']   # 2 coordinators; their L1 is in another department
    assert {n['upline'] for n in roots} == {'Báo cáo cho: Trương Hoàng Phát (EMP-018)'}


@pytest.mark.br('BR-30.1')
@pytest.mark.req('DR-01')
def test_direct_report_count_is_the_same_on_every_chart(client, db):
    """CR-002 card "N direct report": counted by the backend over the whole group, so a department chart does not
    undercount people of other departments or campuses (reviewer G4.1 on CR-002, finding 1). Seed: everyone Active."""
    h = login(client, USERS['CHR'])

    def nodes(org, dept=None):
        chart = client.get('/api/org-chart', params={'org': org, **({'dept': dept} if dept else {})}, headers=h).json()
        return {n['emp_code']: n for n, _ in walk(chart['roots'])}
    sla_c01, sla_c04 = nodes('C01', 'DEP-SLA'), nodes('C04', 'DEP-SLA')
    assert len(sla_c01['EMP-017']['children']) == 2 and sla_c01['EMP-017']['direct_report_count'] == 7
    assert sla_c04['EMP-055']['children'] == [] and sla_c04['EMP-055']['direct_report_count'] == 6
    assert nodes('HQ')['EMP-002']['direct_report_count'] == 5                    # 5 Principals, all in campuses
    assert nodes('C02')['EMP-036']['direct_report_count'] == 6
    team = {}
    for e in db.scalars(select(Employee).where(Employee.status == 'Active')):
        team[e.reports_to] = team.get(e.reports_to, 0) + 1
    for org in CAMPUS_SIZE:
        for code, n in nodes(org).items():
            assert n['direct_report_count'] == team.get(code, 0), code


@pytest.mark.br('BR-12.1')
@pytest.mark.ts('TS-16.1')
def test_corporate_hr_of_c02_opens_c04(client, db):
    h = login(client, USERS['CHR_C02'])
    units = client.get('/api/org-units', headers=h).json()['units']
    assert all(d['allowed_actions'] == ['show_details'] for u in units for d in u['departments'])
    chart = client.get('/api/org-chart', params={'org': 'C04'}, headers=h)
    assert chart.status_code == 200
    c04 = set(db.scalars(select(Employee.emp_code).where(Employee.org_code == 'C04')))
    assert people(chart.json()) == c04
    rows = client.get('/api/employees', params={'org': 'C04'}, headers=h).json()['rows']
    assert {r['emp_code'] for r in rows} == c04
    assert client.get(f'/api/employees/{sorted(c04)[0]}', headers=h).status_code == 200


@pytest.mark.br('BR-29.1', 'BR-45.1')
def test_panel_shows_l1_and_backup_exactly_as_hrms(client):
    """Every person: Reports To (= L1) and backup resource as in the Employee sheet; functional manager is not L1
    and is not in the panel (7.2 only)."""
    h = login(client, USERS['CHR'])
    for c in raw_employees():
        p = client.get(f'/api/employees/{c[0]}', headers=h).json()
        assert (p['reports_to'] or {}).get('emp_code') == (c[8] or None), c[0]
        assert (p['backup'] or {}).get('emp_code') == (c[11] or None), c[0]
        assert p['status'] == c[13] and 'functional_manager' not in p and 'work_email' not in p
    acc = client.get('/api/employees/EMP-043', headers=h).json()     # school accountant: functional manager EMP-015
    assert acc['reports_to']['emp_code'] == 'EMP-036'
    roles = client.get('/api/accounts', headers=h).json()
    assert not [a for a in roles if a['emp_code'] == 'EMP-015']      # Finance Controller has no account, never L1


@pytest.mark.req('PM-02')
def test_panel_is_blocked_outside_own_campus(client):
    h = login(client, USERS['EMP_C02'])
    assert client.get('/api/employees/EMP-039', headers=h).status_code == 200
    r = client.get('/api/employees/EMP-022', headers=h)
    assert r.status_code == 403 and r.json()['code'] == 'PM-02'


@pytest.mark.br('BR-45.1')
@pytest.mark.req('PM-02')
def test_no_api_writes_department_designation_employee_or_backup():
    """AC-9: HRMS data is read only; the only org write is the PMS eligible flag (PM-40)."""
    writes = {(m.upper(), p) for p, item in app.openapi()['paths'].items() for m in item if m in ('post', 'put', 'patch', 'delete')}
    org_writes = {w for w in writes if w[1].startswith(('/api/employees', '/api/departments', '/api/designations', '/api/org'))}
    assert org_writes == {('PATCH', '/api/designations/{code}/pms-eligible')}
    assert not [w for w in writes if 'backup' in w[1]]
