"""INC-2 menu 8.1: save checks (BR-35.4, DR-15, TS-30.1), duplicate campus (BR-35.3, TS-23.1), create / clone Inactive
(BR-35.2), versions and History (BR-35.9), delete (BR-35.8), Campus HR view (BR-35.1)."""
import pytest
from conftest import login
from inc2_helpers import CAHR_C01, CAHR_C05, CHR, EMP, L1, detail_form, policy_form


@pytest.mark.ts('TS-30.1')
@pytest.mark.br('BR-35.4')
@pytest.mark.parametrize('over, field, words', [
    ({'goal_resubmit_days': 30, 'goal_lock_days': 30}, 'goal_resubmit_days', 'nhỏ hơn số ngày khóa'),
    ({'self_weight': 105}, 'self_weight', 'số nguyên từ 0 đến 100'),
    ({'goal_lock_days': 0}, 'goal_lock_days', 'ít nhất là 1'),
    ({'l1_late_last_date': None}, 'l1_late_last_date', 'bắt buộc'),
    ({'self_weight': 30.5}, 'self_weight', 'số nguyên'),
    ({'self_ext_max_days': -1}, 'self_ext_max_days', 'không được âm'),
    ({'goal_resubmit_days': 0}, 'goal_resubmit_days', 'ít nhất là 1'),
])
def test_ts30_each_bad_value_is_refused_with_its_reason(client, over, field, words):
    h = login(client, CHR)
    before = client.get('/api/policies/POL-2027', headers=h).json()
    r = client.put('/api/policies/POL-2027', json=detail_form(before, **over), headers=h)
    assert r.status_code == 409 and r.json()['code'] == 'BR-35.4'
    assert words in r.json()['fields'][field]
    assert client.get('/api/policies/POL-2027', headers=h).json()['version'] == before['version']


@pytest.mark.br('BR-35.9')
def test_save_needs_a_reason_and_makes_a_version_with_old_new(client):
    h = login(client, CHR)
    d = client.get('/api/policies/POL-2027', headers=h).json()
    r = client.put('/api/policies/POL-2027', json=detail_form(d, self_weight=35, change_reason=' '), headers=h)
    assert r.status_code == 409 and 'change_reason' in r.json()['fields']
    same = client.put('/api/policies/POL-2027', json=detail_form(d), headers=h)
    assert same.status_code == 409 and same.json()['code'] == 'BR-35.9'
    ok = client.put('/api/policies/POL-2027', json=detail_form(d, self_weight=35, change_reason='Thử 35 : 65'), headers=h)
    assert ok.status_code == 200, ok.text
    assert (ok.json()['version'], ok.json()['self_weight'], ok.json()['l1_weight']) == (2, 35, 65)
    hist = client.get('/api/policies/POL-2027/history', headers=h).json()
    last = [x for x in hist if x['kind'] == 'version'][-1]
    assert last['reason'] == 'Thử 35 : 65' and last['by'] == 'Bùi Thị Thảo'
    assert {(c['field'], c['old'], c['new']) for c in last['changes']} == {('self_weight', 30, 35), ('l1_weight', 70, 65)}


@pytest.mark.br('BR-35.9')
def test_seed_history_of_pol_2026_has_version_2(client):
    hist = client.get('/api/policies/POL-2026/history', headers=login(client, CHR)).json()
    v2 = [x for x in hist if x['version'] == 2][0]
    assert v2['reason'] == 'Tăng phần self lên 30%'
    assert {(c['field'], c['old'], c['new']) for c in v2['changes']} == {('self_weight', 20, 30), ('l1_weight', 80, 70)}


@pytest.mark.br('BR-35.2')
@pytest.mark.req('TR-appraisal_policy.create_or_clone_policy>inactive')
def test_create_and_clone_are_inactive(client):
    h = login(client, CHR)
    new = client.post('/api/policies', json=policy_form(appraisal_year=2028), headers=h)
    assert new.status_code == 200, new.text
    assert (new.json()['status'], new.json()['version'], new.json()['cloned_from']) == ('Inactive', 1, None)
    src = client.get('/api/policies/POL-2026', headers=h).json()
    clone = client.post('/api/policies', json=detail_form(src, policy_name='Bản clone', cloned_from='POL-2026',
                                                          change_reason='Clone từ POL-2026'), headers=h)
    assert clone.status_code == 200, clone.text
    assert (clone.json()['status'], clone.json()['cloned_from'], clone.json()['campuses']) == \
        ('Inactive', 'POL-2026', ['C01', 'C02', 'C03', 'C04', 'C05'])


@pytest.mark.ts('TS-23.1')
@pytest.mark.br('BR-35.3')
@pytest.mark.req('TR-appraisal_policy.toggle_on>active')
def test_ts23_duplicate_campus_blocks_toggle_and_save(client):
    h = login(client, CHR)
    src = client.get('/api/policies/POL-2026', headers=h).json()
    code = client.post('/api/policies', json=detail_form(src, policy_name='Bản clone', cloned_from='POL-2026'),
                       headers=h).json()['policy_code']
    assert code == 'POL-2026-02'                                                # DR-44
    clone = client.get(f'/api/policies/{code}', headers=h).json()
    assert 'toggle_on' not in clone['allowed_actions'] and 'POL-2026' in clone['blocked']['toggle_on']
    r = client.post(f'/api/policies/{code}/toggle', json={'active': True}, headers=h)
    assert r.status_code == 409 and r.json()['code'] == 'BR-35.3'
    assert 'C01, C02, C03, C04, C05 đã thuộc POL-2026' in r.json()['message']
    for code in ('POL-2027', 'POL-2027-C05'):
        ok = client.post(f'/api/policies/{code}/toggle', json={'active': True}, headers=h)
        assert ok.status_code == 200 and ok.json()['status'] == 'Active', ok.text
    p27 = client.get('/api/policies/POL-2027', headers=h).json()
    bad = client.put('/api/policies/POL-2027', json=detail_form(p27, campuses=['C01', 'C02', 'C03', 'C04', 'C05']), headers=h)
    assert bad.status_code == 409 and bad.json()['code'] == 'BR-35.3'
    assert 'C05 đã thuộc POL-2027-C05' in bad.json()['fields']['campuses']


@pytest.mark.br('BR-35.9')
@pytest.mark.req('TR-appraisal_policy.toggle_off>inactive')
def test_toggle_is_an_event_not_a_version(client):
    h = login(client, CHR)
    client.post('/api/policies/POL-2027/toggle', json={'active': True}, headers=h)
    off = client.post('/api/policies/POL-2027/toggle', json={'active': False}, headers=h)
    assert off.status_code == 200 and (off.json()['status'], off.json()['version']) == ('Inactive', 1)
    events = [x['event'] for x in client.get('/api/policies/POL-2027/history', headers=h).json() if x['kind'] == 'event']
    assert events == ['Bật (Inactive → Active)', 'Tắt (Active → Inactive)']


@pytest.mark.br('BR-35.8')
@pytest.mark.req('TR-appraisal_policy.delete_policy>x_a')
def test_delete_only_a_policy_no_cycle_fixed(client):
    h = login(client, CHR)
    used = client.delete('/api/policies/POL-2025', headers=h)                  # fixed into the 5 CYC-2025
    assert used.status_code == 409 and used.json()['code'] == 'BR-35.8'
    assert client.delete('/api/policies/POL-2027', headers=h).status_code == 200
    assert client.get('/api/policies/POL-2027', headers=h).status_code == 404


@pytest.mark.br('BR-35.1')
@pytest.mark.req('PM-10')
def test_campus_hr_sees_only_active_or_fixed_policies_of_his_campus(client):
    h1 = login(client, CAHR_C01)
    r = client.get('/api/policies', headers=h1).json()
    assert [x['policy_code'] for x in r['rows']] == ['POL-2026', 'POL-2025'] and r['can_create'] is False
    assert all(x['allowed_actions'] == [] for x in r['rows'])
    assert client.get('/api/policies/POL-2027', headers=h1).status_code == 403
    client.post('/api/policies/POL-2027-C05/toggle', json={'active': True}, headers=login(client, CHR))
    c05 = [x['policy_code'] for x in client.get('/api/policies', headers=login(client, CAHR_C05)).json()['rows']]
    assert 'POL-2027-C05' in c05
    assert 'POL-2027-C05' not in [x['policy_code'] for x in client.get('/api/policies', headers=h1).json()['rows']]
    assert client.put('/api/policies/POL-2026', json=policy_form(), headers=h1).status_code == 403


@pytest.mark.req('PM-10')
@pytest.mark.parametrize('who', [L1, EMP])
def test_l1_and_employee_have_no_menu_8_1(client, who):
    h = login(client, who)
    assert client.get('/api/policies', headers=h).status_code == 403
    assert client.get('/api/policies/POL-2026', headers=h).status_code == 403
    assert client.post('/api/policies', json=policy_form(policy_code='X'), headers=h).status_code == 403
