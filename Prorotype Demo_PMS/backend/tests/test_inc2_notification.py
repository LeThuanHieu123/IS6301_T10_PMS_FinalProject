"""INC-2 menu 8.4 (PM-38, DR-33): the 23 types (v29), on / off, content, reminder schedule; every role reads, only Corporate HR
edits (v21, CR-024); seed layer L1 (CR-001 row 1)."""
import datetime as dt

import pytest
from conftest import login
from inc2_helpers import CAHR_C01, CHR, CHR_C01, EMP, L1, cycle

from app.services.notify.schedule import is_reminder_day, reminder_days

DESIGN_05 = ['GOAL_ASSIGNED', 'NO_TEMPLATE', 'CYCLE_NO_POLICY', 'GOAL_REAPPLIED', 'REQUEST_SUBMITTED', 'REQUEST_AUTO_REJECTED',
             'REQUEST_APPROVED', 'REQUEST_REJECTED', 'REQUEST_WITHDRAWN_BY_REVOKE', 'MY_SELF_SUBMITTED', 'MY_L1_SUBMITTED',
             'MY_COMMENT_NEW', 'YE_SELF_SUBMITTED', 'NORMALIZATION_START', 'RESULT_PUBLISHED', 'GOAL_SUBMIT_REMINDER',
             'TEMPLATE_APPLY_REMINDER', 'RESUBMIT_OVERDUE', 'MY_SELF_REMINDER', 'MY_L1_REMINDER', 'YE_SELF_REMINDER',
             'YE_L1_REMINDER', 'YE_L1_LATE_REMINDER']  # v29: 23 types


@pytest.mark.br('DR-33')
@pytest.mark.req('PM-38')
def test_the_20_types_of_design_05(client):
    got = client.get('/api/notification-settings', headers=login(client, CHR)).json()
    rows = got['rows']
    assert got['can_edit'] and [r['event_code'] for r in rows] == DESIGN_05
    assert all(r['enabled'] for r in rows)
    late = {r['event_code']: r for r in rows}['YE_L1_LATE_REMINDER']
    assert (late['offset_days'], late['recipients']) == ([1, 7, 14], ['L1 Manager', 'Campus HR'])
    assert {r['event_code']: r for r in rows}['CYCLE_NO_POLICY']['offset_days'] is None


@pytest.mark.br('DR-33')
@pytest.mark.req('PM-38')
def test_edit_content_and_schedule_unknown_variable_refused(client):
    h = login(client, CHR)
    bad = client.put('/api/notification-settings/YE_SELF_REMINDER', json={'enabled': True, 'template': 'Hạn {ngày mai}',
                                                                         'offset_days': [-3, 0]}, headers=h)
    assert bad.status_code == 409 and '{ngày mai}' in bad.json()['fields']['template']
    ok = client.put('/api/notification-settings/YE_SELF_REMINDER',
                    json={'enabled': True, 'template': 'Nhắc lần nữa: {chu kỳ}, hạn {hạn}.', 'offset_days': [0, -5, -1]}, headers=h)
    assert ok.status_code == 200 and ok.json()['offset_days'] == [-5, -1, 0] and ok.json()['updated_by'] == 'Bùi Thị Thảo'
    ev = client.put('/api/notification-settings/GOAL_ASSIGNED', json={'enabled': True, 'template': 'x', 'offset_days': [1]}, headers=h)
    assert ev.status_code == 409 and 'offset_days' in ev.json()['fields']


@pytest.mark.br('DR-33')
def test_a_type_switched_off_sends_nothing(client, db):
    h = login(client, CHR)
    row = {r['event_code']: r for r in client.get('/api/notification-settings', headers=h).json()['rows']}['CYCLE_NO_POLICY']
    client.put('/api/notification-settings/CYCLE_NO_POLICY', json={**row, 'enabled': False}, headers=h)
    hc = login(client, CAHR_C01)
    form = client.get(f'/api/cycles/{cycle(db, "CYC-2025", "C01").id}/clone-preview?year=2026', headers=hc).json()
    form = {**form, **{k: v.replace('2026', '2029') for k, v in form.items() if isinstance(v, str)}}
    c = client.post('/api/cycles', json={**form, 'clone_from_id': None}, headers=hc).json()
    r = client.post(f'/api/cycles/{c["id"]}/activate', headers=hc)
    assert r.status_code == 409 and 'Đã báo' not in r.json()['message']
    assert not [n for n in client.get('/api/notifications', headers=login(client, CHR_C01)).json() if n['event_code'] == 'CYCLE_NO_POLICY']


@pytest.mark.br('DR-33')
def test_reminder_days_follow_offsets():
    due = dt.date(2026, 11, 30)                                                # ye_l1_due; max date 15/12 (POL-2026)
    assert reminder_days(due, [1, 7, 14]) == [dt.date(2026, 12, 1), dt.date(2026, 12, 7), dt.date(2026, 12, 14)]
    assert is_reminder_day(dt.date(2026, 6, 20), [-3, 0, 7, 14], dt.date(2026, 6, 17))
    assert not is_reminder_day(dt.date(2026, 6, 20), None, dt.date(2026, 6, 20))


@pytest.mark.req('PM-38')                    # MN-8.4 per role: test_p3_auth_menu.py (owner P3)
@pytest.mark.parametrize('who', [CAHR_C01, L1, EMP])
def test_every_role_reads_8_4_only_corporate_hr_edits(client, who):
    """v21 (CR-024, decision 0025): Campus HR, L1 and Employee read the 23 types, cannot switch or edit any."""
    h = login(client, who)
    got = client.get('/api/notification-settings', headers=h).json()
    assert [r['event_code'] for r in got['rows']] == DESIGN_05 and got['can_edit'] is False
    assert 'MN-8.4' in [m['id'] for m in client.get('/api/auth/me', headers=h).json()['menu']]
    assert client.put('/api/notification-settings/GOAL_ASSIGNED', json={'enabled': False, 'template': 'x'}, headers=h).status_code == 403


def test_seed_layer_l1_matches_the_xlsx(client):
    h = login(client, CHR)
    ps = {p['policy_code']: p for p in client.get('/api/policies', headers=h).json()['rows']}
    assert {k: (v['status'], v['self_weight'], v['campuses']) for k, v in ps.items()} == {
        'POL-2025': ('Inactive', 20, ['C01', 'C02', 'C03', 'C04', 'C05']),
        'POL-2026': ('Active', 30, ['C01', 'C02', 'C03', 'C04', 'C05']),
        'POL-2027': ('Inactive', 30, ['C01', 'C02', 'C03', 'C04']),
        'POL-2027-C05': ('Inactive', 40, ['C05'])}
    assert ps['POL-2026']['version'] == 2
    cs = client.get('/api/cycles', headers=h).json()['rows']
    assert {(c['cycle_code'], c['status'], c['policy_code'], c['my_start_date'], c['goal_lock_date']) for c in cs} == \
        {('CYC-2025', 'Closed', 'POL-2025', '2025-06-01', '2025-05-02')}
    assert sorted(c['org_code'] for c in cs) == ['C01', 'C02', 'C03', 'C04', 'C05']


@pytest.mark.br('DR-33')
@pytest.mark.parametrize('offsets, words', [([], 'ít nhất một ngày'), ([-400, 900], '-30 đến +30'), ([1, 1], 'bị lặp')])
def test_reminder_schedule_needs_days_near_the_due_date(client, offsets, words):
    """Reviewer G4.2 F9."""
    body = {'enabled': True, 'template': 'Nhắc {hạn}', 'offset_days': offsets}
    r = client.put('/api/notification-settings/YE_L1_REMINDER', json=body, headers=login(client, CHR))
    assert r.status_code == 409 and words in r.json()['fields']['offset_days']
