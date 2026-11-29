"""CR-018 requests (decision 0018 B2 - B5, docs v18): a request has its own status (statuses.yaml Campus Request,
BR-41.1), tab Yêu cầu sửa đổi groups requests by template and counts templates waiting (DR-50, TS-39.1), the page of a
request shows the whole template with the changed items marked (decision 0018 B4), History differs by role (DR-51,
TS-39.2). Starting state S-REQ2026 (25/04/2026)."""
import pytest
from conftest import login
from inc4_helpers import CAHR_C01, CAHR_C02, CAHR_C04, CAHR_C05, CHR_011, content_of, detail, form_of, propose, requests_2026
from sqlalchemy import select

from app.data.campus_tables import CampusRequest


def _post(client, h, req: str, what: str, body: dict):
    return client.post(f'/api/campus-requests/{req}/{what}', json=body, headers=h)


@pytest.mark.ts('TS-39.1')
@pytest.mark.br('BR-41.1')
@pytest.mark.req('DR-50')
def test_ts39_tab_groups_requests_and_counts_templates(client, db):
    requests_2026(db)
    tab = client.get('/api/campus-requests', headers=login(client, CHR_011)).json()
    assert tab['waiting_templates'] == 1
    assert [(g['template_code'], g['waiting'], [(r['req_code'], r['status']) for r in g['requests']]) for g in tab['groups']] == [
        ('TPL-TCH', 1, [('REQ-005', 'Waiting Approval'), ('REQ-001', 'Approved')]),
        ('TPL-AST', 0, [('REQ-003', 'Approved'), ('REQ-002', 'Rejected')]),
        ('TPL-NAS', 0, [('REQ-004', 'Withdrawn')])]
    c04 = client.get('/api/campus-requests', headers=login(client, CAHR_C04)).json()
    assert c04['waiting_templates'] == 0 and [g['template_code'] for g in c04['groups']] == ['TPL-AST']


@pytest.mark.ts('TS-39.1')
@pytest.mark.req('DR-50')
def test_request_page_shows_the_whole_template_with_changes_marked(client, db):
    requests_2026(db)
    h = login(client, CHR_011)
    r = client.get('/api/campus-requests/REQ-005', headers=h).json()
    t = r['template']
    assert len(t['kras']) == 5 and t['kra_total'] == 100 and t['applicable_campus_codes'] == ['C01', 'C02', 'C03', 'C04', 'C05']
    kra01 = next(k for k in t['kras'] if k['kra_code'] == 'KRA-01')
    marked = {p['kpi_code']: p['change']['new'] for p in kra01['kpis'] if p['change']}
    assert set(marked) == {'ACA-01', 'ACA-02', 'ACA-05'}                       # ACA-05 added, the two weights changed
    aca05 = next(p['change'] for p in kra01['kpis'] if p['kpi_code'] == 'ACA-05')
    assert aca05['old'] is None and r['template_open'] is True                  # not in the bản gốc: shown "—" (B6)
    others = [p for k in t['kras'] if k['kra_code'] != 'KRA-01' for p in k['kpis']]
    assert others and all(p['change'] is None and p['rubric_change'] is None for p in others)
    nas = client.get('/api/campus-requests/REQ-004', headers=h).json()['template']   # C05 dropped OPS-02
    kra07 = next(k for k in nas['kras'] if k['kra_code'] == 'KRA-07')
    assert [x['key'] for x in kra07['removed_kpis']] == ['kpi:OPS-02'] and 'OPS-02' not in [p['kpi_code'] for p in kra07['kpis']]
    com01 = client.get('/api/campus-requests/REQ-001', headers=h).json()['template']
    p = next(p for k in com01['kras'] for p in k['kpis'] if p['kpi_code'] == 'COM-01')
    assert p['rubric_change']['key'] == 'rubric:COM-01' and p['rubric_change']['rubric_old'][0]['range_from'] == 4.8
    assert p['rubric'][0]['range_from'] == 4.6                                  # the proposal (New)


@pytest.mark.ts('TS-39.2')
@pytest.mark.req('DR-51')
def test_ts39_history_by_role(client, db):
    requests_2026(db)
    hist = client.get('/api/templates/TPL-TCH/history', headers=login(client, CHR_011)).json()
    assert [x['event'] for x in hist] == ['Publish v1']                         # bản gốc only, no request
    mine = client.get('/api/templates/TPL-TCH/history', headers=login(client, CAHR_C02)).json()
    assert [(x['biz_date'], x['event']) for x in mine] == [                     # v19 TS-39.2: approved, then Applied
        ('2026-01-05', 'Nhận version v1 (Corporate HR publish)'),
        ('2026-01-10', 'REQ-001 được duyệt (CYC-2026)'),
        ('2026-01-14', 'Apply bản đã duyệt REQ-001 (CYC-2026) · bản đang dùng của C02 đổi')]
    assert [c['item'] for c in mine[2]['changes']] == ['Rubric COM-01']


@pytest.mark.br('BR-41.3', 'BR-41.6')
@pytest.mark.req('TR-campus_request.send_for_approval>waiting_approval', 'TR-campus_request.withdraw_request>withdrawn',
                 'TR-campus_request.approve_request>approved', 'TR-campus_request.reject_request>rejected')
def test_request_status_is_its_own(client, db):
    requests_2026(db)
    h5 = login(client, CAHR_C05)
    d = detail(client, h5, 'TPL-NAS')
    form = form_of(content_of(d), {'OPS-01': '70', 'OPS-03': '30'}, drop=('OPS-02',))
    sent = propose(client, h5, 'TPL-NAS', 'C05', form, d['campus']['revision']).json()
    assert (sent['req_code'], sent['status_after']) == ('REQ-006', 'Waiting Approval')
    again = propose(client, h5, 'TPL-NAS', 'C05', form, detail(client, h5, 'TPL-NAS')['campus']['revision'])
    assert again.status_code in (403, 409)                                     # one waiting request per template per campus
    out = _post(client, h5, 'REQ-006', 'withdraw', {'reason': 'gửi nhầm'}).json()
    assert out['status'] == 'Withdrawn' and detail(client, h5, 'TPL-NAS')['campus']['status'] == 'Applied'
    h2 = login(client, CAHR_C02)
    d = detail(client, h2, 'TPL-NAS')
    propose(client, h2, 'TPL-NAS', 'C02', form_of(content_of(d), {'OPS-01': '50', 'OPS-02': '20'}), d['campus']['revision'])
    chr_ = login(client, CHR_011)
    assert _post(client, chr_, 'REQ-007', 'reject', {'reason': 'Giữ trọng số chung', 'line_reasons': {}}).json()['status'] == 'Rejected'
    d = detail(client, h2, 'TPL-NAS')
    propose(client, h2, 'TPL-NAS', 'C02', form_of(content_of(d), {'OPS-01': '50', 'OPS-02': '20'}), d['campus']['revision'])
    assert _post(client, chr_, 'REQ-008', 'approve', {}).json()['status'] == 'Approved'
    statuses = dict(db.execute(select(CampusRequest.req_code, CampusRequest.status)).all())
    assert {k: statuses[k] for k in ('REQ-006', 'REQ-007', 'REQ-008')} == {'REQ-006': 'Withdrawn', 'REQ-007': 'Rejected', 'REQ-008': 'Approved'}


@pytest.mark.br('BR-41.6', 'BR-41.4')
@pytest.mark.req('DR-50')
def test_two_campuses_wait_on_one_template_and_revoke_withdraws_both(client, db):
    """Decision 0018 B3, B5.3: C03 waits on REQ-005 of TPL-TCH, C01 can still send for TPL-TCH; the tab counts TPL-TCH
    once; revoke turns both requests Withdrawn (BR-41.4)."""
    requests_2026(db)
    h1 = login(client, CAHR_C01)
    d = detail(client, h1, 'TPL-TCH')
    form = form_of(content_of(d), {'ACA-01': '40', 'ACA-02': '40'}, add={'KRA-01': [('ACA-05', '20')]})
    sent = propose(client, h1, 'TPL-TCH', 'C01', form, d['campus']['revision']).json()
    assert (sent['req_code'], sent['status_after']) == ('REQ-006', 'Waiting Approval')
    chr_ = login(client, CHR_011)
    tab = client.get('/api/campus-requests', headers=chr_).json()
    tch = next(g for g in tab['groups'] if g['template_code'] == 'TPL-TCH')
    assert tab['waiting_templates'] == 1 and tch['waiting'] == 2                 # 2 requests waiting, 1 template
    rev = detail(client, chr_, 'TPL-TCH')['revision']
    assert client.post('/api/templates/TPL-TCH/revoke', json={'revision': rev, 'reason': 'Sửa rubric'}, headers=chr_).status_code == 200
    statuses = dict(db.execute(select(CampusRequest.req_code, CampusRequest.status)).all())
    assert (statuses['REQ-005'], statuses['REQ-006']) == ('Withdrawn', 'Withdrawn')
    assert client.get('/api/campus-requests', headers=chr_).json()['waiting_templates'] == 0
