"""INC-2 menu 8.2: clone and activate (TS-21.1, BR-35.5), no policy (TS-21.2), lock date (BR-39.3), DR-02 warning,
edit rules, scope of PM-09."""
import datetime as dt

import pytest
from conftest import login
from inc2_helpers import CAHR_C01, CAHR_C02, CHR, CHR_ALL, CHR_C01, EMP, L1, cycle, go


def _clone_2026(client, h, db, org='C01', **over):
    src = cycle(db, 'CYC-2025', org)
    form = client.get(f'/api/cycles/{src.id}/clone-preview?year=2026', headers=h).json()
    return client.post('/api/cycles', json={**form, **over}, headers=h)


@pytest.mark.ts('TS-21.1')
@pytest.mark.br('BR-35.5', 'BR-39.3')
@pytest.mark.req('TR-appraisal_cycle.create_or_clone_cycle>draft', 'TR-appraisal_cycle.activate_cycle>active', 'PM-09')
def test_ts21_1_clone_2025_and_activate_fixes_pol_2026(client, db):
    go(db, dt.date(2026, 1, 2))
    h = login(client, CAHR_C01)
    r = _clone_2026(client, h, db)
    assert r.status_code == 200, r.text
    d = r.json()
    assert (d['cycle_code'], d['org_code'], d['status'], d['cloned_from'], d['policy_code']) == \
        ('CYC-2026', 'C01', 'Draft', 'CYC-2025', None)                           # clone never copies the policy
    assert (d['my_start_date'], d['ye_self_due'], d['publish_start']) == ('2026-06-01', '2026-10-31', '2026-12-21')
    a = client.post(f'/api/cycles/{d["id"]}/activate', headers=h)
    assert a.status_code == 200, a.text
    d = a.json()
    assert (d['status'], d['policy_code'], d['goal_lock_date'], d['last_adjust_date']) == \
        ('Active', 'POL-2026', '2026-05-02', '2026-05-01')
    assert d['policy']['self_weight'] == 30 and d['policy']['l1_weight'] == 70 and d['policy']['fixed_at'].startswith('2026-01-02')
    assert d['warnings'] == [] and d['editable_fields'] == ['cycle_name', 'my_start_date']
    events = [(e['event'], e['to_status']) for e in client.get(f'/api/cycles/{d["id"]}/history', headers=h).json()]
    assert events == [('create_or_clone_cycle', 'Draft'), ('activate_cycle', 'Active')]


@pytest.mark.ts('TS-21.2')
@pytest.mark.br('BR-35.5')
@pytest.mark.br('DR-43')
def test_ts21_2_no_policy_blocks_activation_and_tells_corporate_hr(client, db):
    h = login(client, CAHR_C01)
    form = {f: dt.date(2028, 1, 1).isoformat() for f in ('start_date', 'goal_deadline')}
    form.update(cycle_name='Appraisal Year 2028', my_start_date='2028-06-01', my_self_due='2028-06-20',
                my_l1_due='2028-07-15', my_close_date='2028-07-31', ye_start_date='2028-10-01', ye_self_due='2028-10-31',
                ye_l1_due='2028-11-30', norm_start='2028-12-01', publish_start='2028-12-21', end_date='2028-12-31')
    c = client.post('/api/cycles', json=form, headers=h).json()
    r = client.post(f'/api/cycles/{c["id"]}/activate', headers=h)
    assert r.status_code == 409 and r.json()['code'] == 'BR-35.5' and 'Đã báo Corporate HR' in r.json()['message']
    assert client.get(f'/api/cycles/{c["id"]}', headers=h).json()['status'] == 'Draft'
    for who, gets in ((CHR_C01, True), (CHR_ALL, True), (CHR, False)):           # EMP-011 is in charge of C04 only
        bell = [n for n in client.get('/api/notifications', headers=login(client, who)).json() if n['event_code'] == 'CYCLE_NO_POLICY']
        assert bool(bell) is gets, who
    assert 'CYC-2028 của C01' in bell_text(client)


def bell_text(client) -> str:
    return client.get('/api/notifications', headers=login(client, CHR_C01)).json()[0]['body']


@pytest.mark.br('DR-02')
def test_lock_date_on_or_before_goal_deadline_warns_campus_hr(client, db):
    h = login(client, CAHR_C01)
    r = _clone_2026(client, h, db, my_start_date='2026-03-15')                   # 15/03 - 30 = 13/02 <= 28/02
    a = client.post(f'/api/cycles/{r.json()["id"]}/activate', headers=h).json()
    assert a['goal_lock_date'] == '2026-02-13' and 'DR-02' in a['warnings'][0]


@pytest.mark.br('BR-35.6')
@pytest.mark.br('DR-42')
def test_after_activation_only_name_and_mid_year_start_change(client, db):
    h = login(client, CAHR_C01)
    c = _clone_2026(client, h, db).json()
    draft = client.put(f'/api/cycles/{c["id"]}', json={**c, 'goal_deadline': '2026-03-05'}, headers=h)
    assert draft.status_code == 200 and draft.json()['goal_deadline'] == '2026-03-05'          # Draft: every field
    client.post(f'/api/cycles/{c["id"]}/activate', headers=h)
    d = client.get(f'/api/cycles/{c["id"]}', headers=h).json()
    r = client.put(f'/api/cycles/{c["id"]}', json={**d, 'ye_self_due': '2026-11-02'}, headers=h)
    assert r.status_code == 409 and 'ye_self_due' in r.json()['fields']
    bad = client.put(f'/api/cycles/{c["id"]}', json={**d, 'my_start_date': '2026-06-25'}, headers=h)
    assert bad.status_code == 409 and 'my_self_due' in bad.json()['fields']                  # order kept
    go(db, dt.date(2026, 6, 1))
    late = client.get(f'/api/cycles/{c["id"]}', headers=h).json()
    assert late['status'] == 'Mid-Year' and late['editable_fields'] == ['cycle_name']


@pytest.mark.req('PM-09')
def test_scope_campus_hr_own_campus_corporate_hr_every_campus(client, db):
    h1 = login(client, CAHR_C01)
    rows = client.get('/api/cycles', headers=h1).json()
    assert {r['org_code'] for r in rows['rows']} == {'C01'} and rows['can_create'] is True
    other = cycle(db, 'CYC-2025', 'C02')
    assert client.get(f'/api/cycles/{other.id}', headers=h1).status_code == 403
    assert client.get(f'/api/cycles/{other.id}/clone-preview?year=2026', headers=h1).status_code == 403
    assert client.get(f'/api/cycles/{other.id}', headers=login(client, CAHR_C02)).status_code == 200
    hc = login(client, CHR)
    all_rows = client.get('/api/cycles', headers=hc).json()
    assert len(all_rows['rows']) == 5 and all_rows['can_create'] is True        # CR-009: every campus (DR-45)
    assert _clone_2026(client, hc, db, org='C02').json()['org_code'] == 'C02'
    for who in (L1, EMP):
        assert client.get('/api/cycles', headers=login(client, who)).status_code == 403


@pytest.mark.br('BR-35.6')
@pytest.mark.br('DR-42')
def test_mid_year_start_of_an_active_cycle_only_moves_into_the_future(client, db):
    """Reviewer G4.2 F2: the clock only goes forward, so the new start and the new lock date must be after today."""
    h = login(client, CAHR_C01)
    c = _clone_2026(client, h, db).json()
    client.post(f'/api/cycles/{c["id"]}/activate', headers=h)
    go(db, dt.date(2026, 3, 10))
    d = client.get(f'/api/cycles/{c["id"]}', headers=h).json()
    for day in ('2026-03-01', '2026-04-01'):                                    # start passed; lock 02/03 passed
        r = client.put(f'/api/cycles/{c["id"]}', json={**d, 'my_start_date': day}, headers=h)
        assert r.status_code == 409 and 'sau hôm nay' in r.json()['fields']['my_start_date'], day
    ok = client.put(f'/api/cycles/{c["id"]}', json={**d, 'my_start_date': '2026-06-15'}, headers=h)
    assert ok.status_code == 200 and ok.json()['goal_lock_date'] == '2026-05-16'


@pytest.mark.req('PM-09')
@pytest.mark.br('BR-35.4')
@pytest.mark.br('DR-42')
def test_code_is_not_an_input_and_names_have_the_dictionary_length(client, db):
    """Reviewer G4.2 F3, F4, CR-009: the cycle code is made by the system (DR-44); Text(60) / Text(80) are messages."""
    h = login(client, CAHR_C01)
    c = _clone_2026(client, h, db).json()
    assert 'cycle_code' not in c['editable_fields'] and c['cycle_code'] == 'CYC-2026'
    long = client.put(f'/api/cycles/{c["id"]}', json={**c, 'cycle_name': 'x' * 61}, headers=h)
    assert long.status_code == 409 and '60 ký tự' in long.json()['fields']['cycle_name']
    hc = login(client, CHR)
    p = client.get('/api/policies/POL-2027', headers=hc).json()
    bad = client.put('/api/policies/POL-2027', json={**p, 'policy_name': 'y' * 81, 'change_reason': 'Dài'}, headers=hc)
    assert bad.status_code == 409 and '80 ký tự' in bad.json()['fields']['policy_name']


@pytest.mark.br('BR-35.5')
@pytest.mark.br('DR-43')
def test_no_corporate_hr_in_charge_of_the_campus_then_every_corporate_hr_is_told(client, db):
    """AC-6 (reviewer G4.2 F7): nobody has C01 as campus phụ trách -> every Active Corporate HR gets CYCLE_NO_POLICY."""
    hc = login(client, CHR)
    for a in client.get('/api/accounts', headers=hc).json():
        if 'C01' in a['campuses']:
            body = {'manual_roles': a['manual_roles'], 'campuses': [x for x in a['campuses'] if x != 'C01']}
            assert client.patch(f'/api/accounts/{a["username"]}', json=body, headers=hc).status_code == 200
    h = login(client, CAHR_C01)
    form = client.get(f'/api/cycles/{cycle(db, "CYC-2025", "C01").id}/clone-preview?year=2028', headers=h).json()
    c = client.post('/api/cycles', json=form, headers=h).json()
    assert client.post(f'/api/cycles/{c["id"]}/activate', headers=h).status_code == 409
    for who in (CHR, CHR_ALL, CHR_C01):
        bell = client.get('/api/notifications', headers=login(client, who)).json()
        assert [n for n in bell if n['event_code'] == 'CYCLE_NO_POLICY'], who


@pytest.mark.br('DR-41')
def test_one_running_cycle_per_campus_and_year_drafts_stay_allowed(client, db):
    """G4.2 Q1, BA lead 18/11/2026: CYC-2026 C01 Active -> a second 2026 cycle of C01 (CYC-2026-02) is still a Draft but cannot
    be activated (the button shows why); C02 activates its own CYC-2026."""
    go(db, dt.date(2026, 1, 2))
    h = login(client, CAHR_C01)
    first = _clone_2026(client, h, db).json()
    assert client.post(f'/api/cycles/{first["id"]}/activate', headers=h).status_code == 200
    second = _clone_2026(client, h, db, cycle_name='Appraisal Year 2026 (bản 2)')
    assert second.status_code == 200 and (second.json()['status'], second.json()['cycle_code']) == ('Draft', 'CYC-2026-02')
    d = second.json()
    assert 'activate' not in d['allowed_actions'] and 'CYC-2026 năm 2026 đang chạy (Active)' in d['blocked']['activate']
    r = client.post(f'/api/cycles/{d["id"]}/activate', headers=h)
    assert r.status_code == 409 and r.json()['code'] == 'DR-41'
    assert client.get(f'/api/cycles/{d["id"]}', headers=h).json()['status'] == 'Draft'
    h2 = login(client, CAHR_C02)
    other = _clone_2026(client, h2, db, org='C02').json()
    assert client.post(f'/api/cycles/{other["id"]}/activate', headers=h2).status_code == 200
