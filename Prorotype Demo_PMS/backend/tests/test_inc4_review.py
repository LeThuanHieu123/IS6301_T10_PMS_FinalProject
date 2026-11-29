"""INC-4 approve / reject / withdraw of a campus request: TS-07.1, BR-10.3, BR-11.1, BR-11.2, BR-41.3, DR-06, PM-12
(brief INC-04 AC-4)."""
import pytest
from conftest import login
from inc4_helpers import (
    CAHR_C02,
    CAHR_C04,
    CAHR_C05,
    CHR_011,
    CHR_012,
    apply,
    campus,
    content_of,
    detail,
    form_of,
    lowered_com01,
    propose,
    publish_2026,
)

from app.services.campus import state


def _post(client, h, req: str, what: str, body: dict):
    return client.post(f'/api/campus-requests/{req}/{what}', json=body, headers=h)


@pytest.mark.ts('TS-07.1')
@pytest.mark.br('BR-11.1', 'BR-10.3', 'BR-40.1', 'BR-40.2', 'BR-39.2')
@pytest.mark.req('TR-campus_template.reject_request>rejected', 'TR-campus_template.approve_request>approved', 'PM-12')
def test_ts07_req_002_rejected_with_reasons_req_003_approved(client, db):
    publish_2026(db)
    h, rej, ok = login(client, CAHR_C04), login(client, CHR_011), login(client, CHR_012)
    d = detail(client, h, 'TPL-AST')
    r2 = propose(client, h, 'TPL-AST', 'C04', form_of(content_of(d), {'KRA-03': '40', 'KRA-01': '40'}), d['campus']['revision']).json()
    assert r2['req_code'] == 'REQ-001'
    assert _post(client, h, 'REQ-001', 'reject', {'reason': 'x'}).status_code == 403          # Campus HR: PM-12 R only
    no = _post(client, rej, 'REQ-001', 'reject', {'reason': '  '})
    assert no.status_code == 409 and no.json()['fields']['reason'] == 'Ghi lý do từ chối (BR-11.1)'
    out = _post(client, rej, 'REQ-001', 'reject', {'reason': 'Teaching Quality là trọng tâm của trợ giảng, không giảm dưới 50%',
                                                    'line_reasons': {'kra:KRA-01': 'Không giảm dưới 50%'}}).json()
    assert out['status'] == 'Rejected' and out['reviewed_by'] == 'Bùi Thị Thảo'
    assert {x['key']: x['reject_reason'] for x in out['lines']} == {'kra:KRA-01': 'Không giảm dưới 50%', 'kra:KRA-03': None}
    c = campus(client, h, 'TPL-AST')
    assert c['status'] == 'Rejected' and c['has_current'] is False                             # nothing changed in force
    again = propose(client, h, 'TPL-AST', 'C04', form_of(content_of(d), {'COM-02': '60', 'COM-01': '40'}), c['revision']).json()
    assert again['req_code'] == 'REQ-002'
    assert _post(client, ok, 'REQ-002', 'approve', {'comment': None, 'lines': []}).status_code == 422   # BR-11.2: no editing
    done = _post(client, ok, 'REQ-002', 'approve', {}).json()
    assert done['status'] == 'Approved' and done['allowed_actions'] == []
    d = detail(client, h, 'TPL-AST')                                    # v19: approved waits for Apply (decision 0022 B2)
    assert (d['campus']['status'], d['campus']['current'], d['campus']['approved_request']) == ('Approved', None, 'REQ-002')
    assert apply(client, h, 'TPL-AST', 'C04', 'approved', d['campus']['revision']).json()['status_after'] == 'Applied'
    d = detail(client, h, 'TPL-AST')
    assert d['campus']['status'] == 'Applied' and d['campus']['current'] == 'v1 + phần riêng (2)'
    kra03 = next(k for k in d['kras'] if k['kra_code'] == 'KRA-03')
    assert [(p['kpi_code'], p['weight_in_kra'], p['campus_part']) for p in kra03['kpis']] == [('COM-01', 40.0, True), ('COM-02', 60.0, True)]


@pytest.mark.br('BR-11.2', 'BR-06.2')
@pytest.mark.req('DR-06', 'TR-rubric.apply_campus_version>customized')
def test_second_corporate_hr_sees_who_handled_it(client, db):
    publish_2026(db)
    h = login(client, CAHR_C02)
    d = detail(client, h, 'TPL-TCH')
    form = {**form_of(content_of(d)), 'rubrics': {'COM-01': lowered_com01(state.latest(db, 'TPL-TCH'))}}
    assert propose(client, h, 'TPL-TCH', 'C02', form, d['campus']['revision']).json()['req_code'] == 'REQ-001'
    first, second = login(client, CHR_011), login(client, CHR_012)
    shown = client.get('/api/campus-requests/REQ-001', headers=second).json()
    assert shown['allowed_actions'] == ['approve', 'reject']
    assert _post(client, first, 'REQ-001', 'approve', {'comment': 'Đồng ý cho năm 2026'}).status_code == 200
    late = _post(client, second, 'REQ-001', 'reject', {'reason': 'Không đồng ý'})
    assert late.status_code == 409 and late.json()['code'] == 'DR-06'
    assert late.json()['message'].startswith('REQ-001 đã được xử lý bởi Bùi Thị Thảo (Approved')
    rev = campus(client, h, 'TPL-TCH')['revision']                       # v19: the rubric is the campus's once Applied
    assert apply(client, h, 'TPL-TCH', 'C02', 'approved', rev).status_code == 200
    com01 = next(p for k in detail(client, h, 'TPL-TCH')['kras'] for p in k['kpis'] if p['kpi_code'] == 'COM-01')
    assert com01['rubric_campus'] and com01['rubric'][0]['range_from'] == 4.6


@pytest.mark.br('BR-41.3')
@pytest.mark.req('TR-campus_template.withdraw_request>status_tr_c_khi_g_i', 'PM-11')
def test_withdraw_goes_back_to_the_status_before_sending(client, db):
    publish_2026(db)
    h = login(client, CAHR_C05)
    rev = campus(client, h, 'TPL-NAS')['revision']
    assert apply(client, h, 'TPL-NAS', 'C05', 'follow', rev).json()['status_after'] == 'Applied'
    d = detail(client, h, 'TPL-NAS')
    form = form_of(content_of(d), {'OPS-01': '60', 'OPS-03': '40'}, drop=('OPS-02',))
    req = propose(client, h, 'TPL-NAS', 'C05', form, d['campus']['revision']).json()['req_code']
    assert _post(client, login(client, CAHR_C04), req, 'withdraw', {}).status_code == 403      # not his campus
    out = _post(client, h, req, 'withdraw', {'reason': 'để rà lại số liệu'}).json()
    assert out['status'] == 'Withdrawn' and out['reviewed_by'] is None
    assert out['review_comment'].endswith('để rà lại số liệu; status quay về Applied')
    c = campus(client, h, 'TPL-NAS')
    assert (c['status'], c['current'], c['pending_request']) == ('Applied', 'v1', None)
    again = _post(client, h, req, 'withdraw', {})
    assert again.status_code == 409 and again.json()['code'] == 'DR-06'
