"""INC-2: fields lock by stage (BR-35.6, BR-35.7, DR-16, TS-21.4) and switching off a policy in use (BR-35.8, TS-21.5)."""
import datetime as dt

import pytest
from conftest import login
from inc2_helpers import CAHR_C01, CHR, cycle, detail_form, go, open_2026

from app.core.auth import actor_for
from app.core.permissions import grants
from app.services.cycle import activate, cycles


@pytest.mark.ts('TS-21.4')
@pytest.mark.br('BR-35.7')
def test_ts21_4_ratio_editable_before_year_end_locked_after(client, db):
    open_2026(db)
    h = login(client, CHR)
    d = client.get('/api/policies/POL-2026', headers=h).json()
    assert d['locked_fields'].keys() == {'appraisal_year'}                     # the year is set at creation (BR-35.11)
    ok = client.put('/api/policies/POL-2026', json=detail_form(d, self_weight=35, change_reason='Thử trước 01/10'), headers=h)
    assert ok.status_code == 200 and ok.json()['version'] == 3, ok.text
    go(db, dt.date(2026, 10, 1))
    d = client.get('/api/policies/POL-2026', headers=h).json()
    assert {'self_weight', 'self_ext_max_days', 'l1_late_last_date'} <= d['locked_fields'].keys()
    assert 'Year-End' in d['locked_fields']['self_weight']
    r = client.put('/api/policies/POL-2026', json=detail_form(d, self_weight=40), headers=h)
    assert r.status_code == 409 and r.json()['code'] == 'BR-35.7' and 'self_weight' in r.json()['fields']
    renamed = client.put('/api/policies/POL-2026', json=detail_form(d, policy_name='Appraisal Policy 2026 (đổi tên)'), headers=h)
    assert renamed.status_code == 200 and renamed.json()['version'] == 4                 # name always editable


@pytest.mark.br('BR-35.7')
def test_year_and_used_campus_lock_once_a_cycle_fixed_the_policy(client, db):
    open_2026(db)
    h = login(client, CHR)
    d = client.get('/api/policies/POL-2026', headers=h).json()
    year = client.put('/api/policies/POL-2026', json=detail_form(d, appraisal_year=2027), headers=h)
    assert year.status_code == 409 and 'appraisal_year' in year.json()['fields']
    drop = client.put('/api/policies/POL-2026', json=detail_form(d, campuses=['C01', 'C02', 'C03', 'C04']), headers=h)
    assert drop.status_code == 409 and 'Không bỏ được C05' in drop.json()['fields']['campuses']
    assert d['fixed_campuses'] == ['C01', 'C02', 'C03', 'C04', 'C05']


@pytest.mark.br('DR-16')
def test_one_cycle_of_a_shared_policy_is_enough_to_lock(client, db):
    """C01 opens Year-End on 01/09 (set while Draft); the other 4 campuses still on 01/10."""
    go(db, dt.date(2026, 1, 2))
    hr = actor_for(db, CAHR_C01)
    found = grants(hr, 'PM-09', 'C')
    form = cycles.clone_preview(db, hr, found, cycle(db, 'CYC-2025', 'C01').id, 2026)
    new = cycles.create(db, hr, found, {**form, 'ye_start_date': dt.date(2026, 9, 1)})
    activate.activate(db, hr, found, new['id'])
    go(db, dt.date(2026, 9, 1))
    locked = client.get('/api/policies/POL-2026', headers=login(client, CHR)).json()['locked_fields']
    assert 'CYC-2026 C01 đã sang Year-End' in locked['self_weight']


@pytest.mark.br('BR-35.6')
def test_lock_days_editable_before_goal_assignment_and_cycles_follow(client, db):
    open_2026(db)
    h = login(client, CHR)
    d = client.get('/api/policies/POL-2026', headers=h).json()
    r = client.put('/api/policies/POL-2026', json=detail_form(d, goal_lock_days=20, change_reason='Khóa 20 ngày'), headers=h)
    assert r.status_code == 200, r.text
    assert cycle(db, 'CYC-2026', 'C03').goal_lock_date == dt.date(2026, 5, 12)          # 01/06 - 20
    c01 = cycle(db, 'CYC-2026', 'C01')
    hc = login(client, CAHR_C01)
    body = {**client.get(f'/api/cycles/{c01.id}', headers=hc).json(), 'my_start_date': '2026-06-10'}
    moved = client.put(f'/api/cycles/{c01.id}', json=body, headers=hc)
    assert moved.status_code == 200, moved.text
    assert (moved.json()['goal_lock_date'], moved.json()['last_adjust_date']) == ('2026-05-21', '2026-05-20')


@pytest.mark.ts('TS-21.5')
@pytest.mark.br('BR-35.8')
def test_ts21_5_cannot_switch_off_a_policy_with_open_cycles(client, db):
    open_2026(db)
    h = login(client, CHR)
    d = client.get('/api/policies/POL-2026', headers=h).json()
    assert 'toggle_off' not in d['allowed_actions'] and 'còn 5 chu kỳ chưa Closed' in d['blocked']['toggle_off']
    r = client.post('/api/policies/POL-2026/toggle', json={'active': False}, headers=h)
    assert r.status_code == 409 and r.json()['code'] == 'BR-35.8'
    assert client.get('/api/policies/POL-2026', headers=h).json()['status'] == 'Active'


@pytest.mark.br('BR-35.6')
def test_lock_days_locked_once_a_fixed_cycle_is_past_active(client, db):
    """Reviewer G4.2 F1: a Closed cycle (POL-2025) and a cycle in Mid-Year (POL-2026 from 01/06) have assigned goals."""
    h = login(client, CHR)
    p25 = client.get('/api/policies/POL-2025', headers=h).json()
    assert {'goal_lock_days', 'goal_resubmit_days'} <= p25['locked_fields'].keys()
    r = client.put('/api/policies/POL-2025', json=detail_form(p25, goal_lock_days=10), headers=h)
    assert r.status_code == 409 and 'goal_lock_days' in r.json()['fields']
    assert cycle(db, 'CYC-2025', 'C01').goal_lock_date == dt.date(2025, 5, 2)
    open_2026(db)
    assert 'goal_lock_days' not in client.get('/api/policies/POL-2026', headers=h).json()['locked_fields']
    go(db, dt.date(2026, 6, 1))
    p26 = client.get('/api/policies/POL-2026', headers=h).json()
    assert 'đã bắt đầu giao mục tiêu' in p26['locked_fields']['goal_resubmit_days']


@pytest.mark.br('BR-35.7')
def test_adding_a_campus_is_allowed_removing_a_used_one_is_not(client, db):
    """AC-7 (reviewer G4.2 F7): POL-2030 fixed into CYC-2030 of C01; C02 can be added, C01 cannot be removed."""
    h = login(client, CHR)
    base = client.get('/api/policies/POL-2027', headers=h).json()
    client.post('/api/policies', json=detail_form(base, appraisal_year=2030, campuses=['C01'],
                                                  l1_late_last_date='2030-12-15'), headers=h)
    client.post('/api/policies/POL-2030/toggle', json={'active': True}, headers=h)
    hc = login(client, CAHR_C01)
    src = cycle(db, 'CYC-2025', 'C01')
    form = client.get(f'/api/cycles/{src.id}/clone-preview?year=2030', headers=hc).json()
    c = client.post('/api/cycles', json=form, headers=hc).json()
    assert client.post(f'/api/cycles/{c["id"]}/activate', headers=hc).json()['policy_code'] == 'POL-2030'
    d = client.get('/api/policies/POL-2030', headers=h).json()
    add = client.put('/api/policies/POL-2030', json=detail_form(d, campuses=['C01', 'C02'], change_reason='Thêm C02'), headers=h)
    assert add.status_code == 200 and add.json()['campuses'] == ['C01', 'C02']
    drop = client.put('/api/policies/POL-2030', json=detail_form(add.json(), campuses=['C02']), headers=h)
    assert drop.status_code == 409 and 'Không bỏ được C01' in drop.json()['fields']['campuses']


@pytest.mark.br('BR-35.1')
@pytest.mark.req('PM-09')
def test_campus_hr_sees_only_the_cycles_of_his_campus_on_a_policy(client, db):
    """Reviewer G4.2 F5: PM-09 is R/campus for Campus HR, also inside the policy detail."""
    open_2026(db)
    mine = client.get('/api/policies/POL-2026', headers=login(client, CAHR_C01)).json()
    assert [(c['cycle_code'], c['org_code']) for c in mine['cycles']] == [('CYC-2026', 'C01')]
    assert len(client.get('/api/policies/POL-2026', headers=login(client, CHR)).json()['cycles']) == 5
