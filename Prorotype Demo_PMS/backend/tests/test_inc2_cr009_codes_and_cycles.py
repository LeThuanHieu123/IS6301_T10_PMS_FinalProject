"""CR-009 (docx / xlsx v13): codes are made by the system (DR-44, BR-35.11) and Corporate HR creates, clones and
activates the cycles of every campus (DR-45, PM-09 Corporate HR C R U / all)."""
import datetime as dt

import pytest
from conftest import login
from inc2_helpers import CAHR_C01, CHR, CHR_C01, cycle, detail_form, go, policy_form
from sqlalchemy import select

from app.core import codes
from app.data.system_tables import AuditLog


@pytest.mark.br('DR-44')
def test_code_patterns_are_short_and_never_repeat():
    assert codes.yearly('POL-2028', []) == 'POL-2028'
    assert codes.yearly('POL-2026', ['POL-2026', 'POL-2027-C05']) == 'POL-2026-02'
    assert codes.yearly('CYC-2026', ['CYC-2026', 'CYC-2026-02', 'CYC-2025']) == 'CYC-2026-03'
    assert codes.sequence('KRA', [f'KRA-0{i}' for i in range(1, 10)], 2) == 'KRA-10'
    assert codes.sequence('REQ', ['REQ-001', 'REQ-004'], 3) == 'REQ-005'
    assert codes.sequence('TPL', ['TPL-TCH', 'TPL-DRAFT'], 2) == 'TPL-01'


@pytest.mark.br('BR-35.11', 'DR-44', 'DR-15')
@pytest.mark.req('TR-appraisal_policy.create_or_clone_policy>inactive')
def test_policy_code_is_made_by_the_system_and_the_year_stays(client):
    h = login(client, CHR)
    first = client.post('/api/policies', json=policy_form(policy_code='TU-NHAP', appraisal_year=2028), headers=h).json()
    assert first['policy_code'] == 'POL-2028'                                   # a typed code is ignored
    second = client.post('/api/policies', json=policy_form(appraisal_year=2028), headers=h).json()
    assert second['policy_code'] == 'POL-2028-02'
    src = client.get('/api/policies/POL-2026', headers=h).json()
    clone = client.post('/api/policies', json=detail_form(src, cloned_from='POL-2026', change_reason='Clone'), headers=h).json()
    assert (clone['policy_code'], clone['cloned_from']) == ('POL-2026-02', 'POL-2026')
    assert client.delete('/api/policies/POL-2028-02', headers=h).status_code in (200, 204)
    again = client.post('/api/policies', json=policy_form(appraisal_year=2028), headers=h).json()
    assert again['policy_code'] == 'POL-2028-03'                                # a deleted code is not given again
    year = client.put('/api/policies/POL-2028', json=detail_form(first, appraisal_year=2029), headers=h)
    assert year.status_code == 409 and year.json()['code'] == 'BR-35.11' and 'clone' in year.json()['fields']['appraisal_year']
    odd = client.post('/api/policies', json=policy_form(appraisal_year=99999), headers=h)
    assert odd.status_code == 409 and 'appraisal_year' in odd.json()['fields']


@pytest.mark.br('DR-44', 'DR-42')
def test_cycle_code_is_made_per_campus_and_the_year_stays(client, db):
    go(db, dt.date(2026, 1, 2))
    h = login(client, CAHR_C01)
    form = client.get(f'/api/cycles/{cycle(db, "CYC-2025", "C01").id}/clone-preview?year=2026', headers=h).json()
    assert 'cycle_code' not in form and form['org_code'] == 'C01'
    a = client.post('/api/cycles', json={**form, 'cycle_code': 'TU-NHAP'}, headers=h).json()
    b = client.post('/api/cycles', json=form, headers=h).json()
    assert (a['cycle_code'], b['cycle_code']) == ('CYC-2026', 'CYC-2026-02')
    r = client.put(f'/api/cycles/{a["id"]}', json={**a, 'cycle_code': 'CYC-2025', 'cycle_name': 'Đổi tên'}, headers=h)
    assert r.status_code == 200 and r.json()['cycle_code'] == 'CYC-2026'      # the code is not an input
    moved = client.put(f'/api/cycles/{a["id"]}', json={**a, 'start_date': '2025-12-01'}, headers=h)
    assert moved.status_code == 409 and 'muốn năm khác thì clone' in moved.json()['fields']['start_date']


@pytest.mark.br('DR-45')
@pytest.mark.req('PM-09', 'TR-appraisal_cycle.create_or_clone_cycle>draft', 'TR-appraisal_cycle.activate_cycle>active')
def test_corporate_hr_creates_clones_and_activates_cycles_of_every_campus(client, db):
    go(db, dt.date(2026, 1, 2))
    hc = login(client, CHR)                                                   # EMP-011, campus phụ trách C04 only
    rows = client.get('/api/cycles', headers=hc).json()
    assert rows['can_create'] is True and all(r['allowed_actions'] == ['clone'] for r in rows['rows'])
    form = client.get(f'/api/cycles/{cycle(db, "CYC-2025", "C03").id}/clone-preview?year=2026', headers=hc).json()
    new = {k: v for k, v in form.items() if k not in ('clone_from_id', 'org_code')}
    no_campus = client.post('/api/cycles', json=new, headers=hc)
    assert no_campus.status_code == 409 and 'org_code' in no_campus.json()['fields']
    c03 = client.post('/api/cycles', json={**new, 'org_code': 'C03'}, headers=hc).json()
    assert (c03['cycle_code'], c03['org_code'], c03['cloned_from']) == ('CYC-2026', 'C03', None)
    c02 = client.post('/api/cycles', json=client.get(f'/api/cycles/{cycle(db, "CYC-2025", "C02").id}/clone-preview?year=2026',
                                                     headers=hc).json(), headers=hc).json()
    assert (c02['cycle_code'], c02['org_code'], c02['cloned_from']) == ('CYC-2026', 'C02', 'CYC-2025')
    assert {'edit', 'activate'} <= set(c03['allowed_actions'])
    act = client.post(f'/api/cycles/{c03["id"]}/activate', headers=hc).json()
    assert (act['status'], act['policy_code']) == ('Active', 'POL-2026')
    roles = set(db.scalars(select(AuditLog.actor_role).where(AuditLog.entity_key == 'CYC-2026 C03')))
    assert roles == {'CHR'}
    other = client.post('/api/cycles', json={**new, 'org_code': 'C02'}, headers=login(client, CAHR_C01))
    assert other.status_code == 403                                           # Campus HR stays on his campus


@pytest.mark.br('DR-45', 'DR-43')
def test_corporate_hr_activating_without_policy_is_named_in_the_bell(client, db):
    hc = login(client, CHR)
    form = client.get(f'/api/cycles/{cycle(db, "CYC-2025", "C01").id}/clone-preview?year=2028', headers=hc).json()
    c = client.post('/api/cycles', json=form, headers=hc).json()
    assert client.post(f'/api/cycles/{c["id"]}/activate', headers=hc).status_code == 409
    bell = [n for n in client.get('/api/notifications', headers=login(client, CHR_C01)).json() if n['event_code'] == 'CYCLE_NO_POLICY']
    assert bell and bell[0]['body'].startswith('Corporate HR Bùi Thị Thảo')
