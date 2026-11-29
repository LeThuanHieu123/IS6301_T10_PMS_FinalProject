"""CR-015 (decision 0015 B3, B4): người / thời gian tạo, cập nhật are written by the system when a save succeeds, like a
code field: a new row gets both, a later save or status change by a user writes "cập nhật" again, Demo tools never do.
Mô tả / Ghi chú keep a small format (bold, italic, underline, lists); their limit counts the letters, not the markup."""
from conftest import login
from inc2_helpers import CAHR_C01, open_2026
from inc3_helpers import CHR, CHR_2, new_kpi

from app.scenarios.inc3_library import publish_2026


def _kra(client, h, code):
    return next(k for k in client.get('/api/kras', headers=h).json()['rows'] if k['kra_code'] == code)


def test_new_kra_is_stamped_and_an_edit_changes_only_updated(client):
    h = login(client, CHR)                                                     # EMP-004 Phạm Đức Long
    seeded = _kra(client, h, 'KRA-07')
    assert seeded['created'] == seeded['updated'] == {'by': 'EMP-011', 'name': 'Bùi Thị Thảo', 'at': '2025-12-15T08:00+07:00'}
    kra = client.post('/api/kras', json={'kra_name': 'Digital Learning'}, headers=h).json()
    assert kra['created']['by'] == 'EMP-004' and kra['created'] == kra['updated']
    assert kra['created']['at'].startswith('2026-01-01T')                       # system date + real time (ADR-10)
    client.post('/api/demo/clock', json={'date': '2026-01-03'}, headers=h)
    edited = client.put('/api/kras/KRA-10', json={'kra_name': 'Digital Learning 2026'}, headers=login(client, CHR_2)).json()
    assert edited['created'] == kra['created']
    assert edited['updated']['by'] == 'EMP-011' and edited['updated']['at'].startswith('2026-01-03T')
    off = client.post('/api/kras/KRA-10/inactivate', headers=h).json()          # a status change is an update too
    assert off['updated']['by'] == 'EMP-004'


def test_a_scenario_stamps_its_person_and_a_job_changes_nothing(db, client):
    """Decision 0017 B1 (CR-017): a scenario step done for a person is stamped with that person: S-CYC2026 clones
    CYC-2026 C01 as Campus HR EMP-027, like History. Review CR-015 F1: the stage job then really moves the cycle (Active →
    Mid-Year on 01/06/2026) inside the request of a signed-in user, and "cập nhật" stays EMP-027. Fails if `current_actor`
    keeps the user on /api/demo. The cycles are opened like S-CYC2026 but inside this test's transaction (`open_2026`, as
    the INC-2 tests do): the scenario endpoint commits for real and would leave CYC-2026 to the next tests."""
    db.info.pop('actor', None)                                                   # a Demo tools call: the system
    open_2026(db)
    h, chr_ = login(client, CAHR_C01), login(client, CHR)                        # EMP-027 Campus HR C01; EMP-004
    c = next(r for r in client.get('/api/cycles', headers=h).json()['rows'] if r['cycle_code'] == 'CYC-2026')
    before = client.get(f'/api/cycles/{c["id"]}', headers=h).json()
    assert before['status'] == 'Active' and before['created']['by'] == before['updated']['by'] == 'EMP-027'   # who it plays
    client.post('/api/demo/clock', json={'date': '2026-06-01'}, headers=chr_)
    after = client.get(f'/api/cycles/{c["id"]}', headers=h).json()
    assert after['status'] == 'Mid-Year' and after['updated'] == before['updated']


def test_publish_scenario_stamps_the_corporate_hr_it_plays(db, client):
    """Decision 0017 B1: after S-TPL2026 the 8 templates show Cập nhật = EMP-004 on 05/01/2026, the same person and day
    as the Publish line of History; Tạo stays the seed (EMP-011, 15/12/2025); TPL-DRAFT is not touched."""
    db.info.pop('actor', None)
    publish_2026(db)
    rows = {r['template_code']: r for r in client.get('/api/templates', headers=login(client, CHR)).json()['rows']}
    seed = {'by': 'EMP-011', 'name': 'Bùi Thị Thảo', 'at': '2025-12-15T08:00+07:00'}
    tch = rows['TPL-TCH']
    assert tch['updated']['by'] == 'EMP-004' and tch['updated']['at'].startswith('2026-01-05T') and tch['created'] == seed
    assert rows['TPL-DRAFT']['updated'] == seed


def test_description_keeps_its_format_and_counts_letters(client):
    h = login(client, CHR)
    rich = '<p onclick="x()"><b>Đạt</b> 80% <a href="javascript:x()">link</a></p><ul><li>một</li></ul><script>alert(1)</script>'
    kra = client.post('/api/kras', json={'kra_name': 'Digital Learning', 'description': rich}, headers=h).json()
    assert kra['description'] == '<p><strong>Đạt</strong> 80% link</p><ul><li>một</li></ul>'
    long = '<p>' + 'a' * 1001 + '</p>'
    r = client.post('/api/kras', json={'kra_name': 'X', 'description': long}, headers=h)
    assert r.status_code == 409 and r.json()['fields']['description'] == 'Mô tả tối đa 1.000 ký tự (đang 1.001)'
    ok = '<p><strong>' + 'a' * 500 + '</strong></p>'                             # 500 letters + markup: still fits
    assert client.post('/api/kpis', json=new_kpi(description=ok), headers=h).status_code == 200
    r = client.post('/api/kpis', json=new_kpi(description='<p></p>'), headers=h)   # format but no letter: empty
    assert r.status_code == 409 and r.json()['fields']['description'] == 'Mô tả bắt buộc'


def test_account_note_and_role_edit_stamp_the_account(client):
    h = login(client, CHR)
    acc = next(a for a in client.get('/api/accounts', headers=h).json() if a['emp_code'] == 'EMP-027')
    assert acc['updated']['by'] == 'EMP-011'
    body = {'manual_roles': acc['manual_roles'], 'campuses': acc['campuses'], 'note': '<p>Phụ trách <em>tuyển dụng</em></p>'}
    out = client.patch(f'/api/accounts/{acc["username"]}', json=body, headers=h).json()
    assert out['note'] == '<p>Phụ trách <em>tuyển dụng</em></p>' and out['updated']['by'] == 'EMP-004'
    assert out['created'] == acc['created']
