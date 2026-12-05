"""INC-4 proposal of a campus (drawer "Đề xuất thay đổi"): TS-06.2, BR-02.3, BR-06.2, BR-07.2, BR-08.2, BR-10.1, BR-10.2,
BR-41.2, DR-05@INC-4, DR-04@INC-4, DR-47@INC-4, PM-11 (brief INC-04 AC-2, AC-3, AC-9)."""
import pytest
from conftest import login
from inc4_helpers import (
    CAHR_C01,
    CAHR_C01_B,
    CAHR_C02,
    CAHR_C04,
    CHR_004,
    L1,
    apply,
    campus,
    content_of,
    detail,
    form_of,
    levels,
    propose,
    publish_2026,
)
from sqlalchemy import func, select

from app.data.campus_tables import CampusRequest


def _count(db) -> int:
    return db.scalar(select(func.count()).select_from(CampusRequest))


@pytest.mark.ts('TS-06.2')
@pytest.mark.br('BR-02.3', 'BR-41.2')
def test_ts06_c04_kpi_total_110_is_blocked_no_request_no_draft(client, db):
    publish_2026(db)
    h = login(client, CAHR_C04)
    d = detail(client, h, 'TPL-AST')
    form = form_of(content_of(d), {'COM-02': '60'})                       # COM-01 still 50: KRA-03 = 110%
    r = propose(client, h, 'TPL-AST', 'C04', form, d['campus']['revision'])
    assert r.status_code == 409 and r.json()['code'] == 'BR-02.3'
    assert 'KRA-03 Parent & Student Engagement: tổng trọng số KPI 110%, cần 100%' in r.json()['fields']['kras']
    assert _count(db) == 0 and campus(client, h, 'TPL-AST')['status'] == 'New'
    chk = propose(client, h, 'TPL-AST', 'C04', form_of(content_of(d), {'COM-02': '60', 'COM-01': '40'}), d['campus']['revision'], check=True)
    assert chk.status_code == 200 and chk.json()['needs_approval'] and chk.json()['req_code'] is None
    assert _count(db) == 0                                                 # check saves nothing (no draft, BR-41.2)


@pytest.mark.br('BR-02.3', 'BR-10.1', 'BR-10.3')
@pytest.mark.req('TR-campus_template.send_for_approval>waiting_approval', 'DR-44@INC-4')
def test_every_kra_is_checked_inside_and_send_makes_req_001(client, db):
    publish_2026(db)
    h = login(client, CAHR_C04)
    d = detail(client, h, 'TPL-AST')
    form = form_of(content_of(d), {'KRA-04': '5', 'KRA-01': '55', 'COM-03': '30'})   # a small KRA is checked inside too (v26)
    r = propose(client, h, 'TPL-AST', 'C04', form, d['campus']['revision'])
    assert r.status_code == 409 and 'KRA-04 Professional Development: tổng trọng số KPI 30%, cần 100%' in r.json()['fields']['kras']
    form = form_of(content_of(d), {'KRA-04': '5', 'KRA-01': '55'})
    r = propose(client, h, 'TPL-AST', 'C04', form, d['campus']['revision'], note='<p>Thử <strong>KRA 5%</strong></p>')
    assert r.status_code == 200, r.text
    assert (r.json()['req_code'], r.json()['status_after']) == ('REQ-001', 'Waiting Approval')
    c = campus(client, h, 'TPL-AST')
    assert c['status'] == 'Waiting Approval' and c['pending_request'] == 'REQ-001' and c['has_current'] is False   # nothing in force yet
    assert 'propose' not in c['allowed_actions'] and c['blocked']['propose'].startswith('Đang có yêu cầu chờ duyệt')


@pytest.mark.br('BR-10.1', 'BR-10.2')
@pytest.mark.req('PM-11')
def test_only_active_kpi_of_the_kra_and_no_kpi_attribute(client, db):
    publish_2026(db)
    h = login(client, CAHR_C04)
    d = detail(client, h, 'TPL-AST')
    rev = d['campus']['revision']
    bad = form_of(content_of(d), {'ACA-01': '40', 'ACA-02': '40'}, add={'KRA-01': [('ACA-06', '20')]})      # ACA-06 Inactive
    r = propose(client, h, 'TPL-AST', 'C04', bad, rev)
    assert r.status_code == 409 and r.json()['code'] == 'BR-10.1' and 'ACA-06' in r.json()['fields']['kpi.ACA-06.kpi_code']
    wrong_kra = form_of(content_of(d), {'ACA-01': '40', 'ACA-02': '40'}, add={'KRA-01': [('OPS-01', '20')]})
    assert propose(client, h, 'TPL-AST', 'C04', wrong_kra, rev).json()['code'] == 'BR-10.1'
    target = form_of(content_of(d))
    target['kras'][0]['kpis'][0]['target'] = 70                             # BR-10.2: the campus never sends a KPI attribute
    assert propose(client, h, 'TPL-AST', 'C04', target, rev).status_code == 422
    assert propose(client, h, 'TPL-AST', 'C01', form_of(content_of(d)), rev).status_code == 403   # not his campus
    assert propose(client, login(client, CHR_004), 'TPL-AST', 'C04', form_of(content_of(d)), rev).status_code == 403   # CHR: R only
    assert propose(client, login(client, L1), 'TPL-AST', 'C02', form_of(content_of(d)), rev).status_code == 403
    ok = form_of(content_of(d), {'ACA-01': '40', 'ACA-02': '40'}, add={'KRA-01': [('ACA-05', '20')]})
    out = propose(client, h, 'TPL-AST', 'C04', ok, rev, check=True).json()
    aca05 = next(x for x in out['lines'] if x['key'] == 'kpi:ACA-05')
    assert (aca05['old'], aca05['new'], aca05['note']) == (None, '20% trong KRA-01', 'Mới đề xuất')


@pytest.mark.br('BR-06.2', 'BR-08.2', 'BR-07.2')
@pytest.mark.req('DR-47@INC-4')
def test_rubric_only_through_the_proposal_range_rule_and_reset(client, db):
    publish_2026(db)
    h = login(client, CAHR_C02)
    d = detail(client, h, 'TPL-TCH')
    rev = d['campus']['revision']
    lv = levels(d, 'COM-01')
    assert client.put('/api/templates/TPL-TCH/rubrics/COM-01', json={'revision': d['revision'], 'levels': lv}, headers=h).status_code == 403
    lv[1]['range_from'] = 4.9                                               # 1B above 1A: overlap (BR-08.1)
    form = {**form_of(content_of(d)), 'rubrics': {'COM-01': lv}}
    r = propose(client, h, 'TPL-TCH', 'C02', form, rev)
    assert r.status_code == 409 and r.json()['code'] == 'BR-08.2' and 'rubric.COM-01.level.1B.range_from' in r.json()['fields']
    lv[1]['range_from'] = 4.5
    out = propose(client, h, 'TPL-TCH', 'C02', {**form_of(content_of(d)), 'rubrics': {'COM-01': lv}}, rev, check=True).json()
    assert [x['key'] for x in out['lines']] == ['rubric:COM-01'] and out['lines'][0]['new'] == '1B từ 4.5'
    same = propose(client, h, 'TPL-TCH', 'C02', {**form_of(content_of(d)), 'rubrics': {'COM-01': levels(d, 'COM-01')}}, rev)
    assert same.status_code == 409 and same.json()['code'] == 'BR-40.6'   # reset to bản gốc = nothing to approve
    added = form_of(content_of(d), {'ACA-01': '50', 'ACA-02': '20'}, add={'KRA-01': [('ACA-05', '30')]})
    x = propose(client, h, 'TPL-TCH', 'C02', added, rev, check=True).json()['lines']
    assert [y['key'] for y in x] == ['kpi:ACA-01', 'kpi:ACA-02', 'kpi:ACA-05']        # ACA-05: default rubric of the rubric chung


@pytest.mark.br('BR-41.2', 'BR-40.6')
@pytest.mark.req('DR-05@INC-4', 'DR-04@INC-4')
def test_two_campus_hr_of_c01_and_draft_not_seen(client, db):
    publish_2026(db)
    a, b = login(client, CAHR_C01), login(client, CAHR_C01_B)
    rev = campus(client, a, 'TPL-TCH')['revision']
    assert apply(client, a, 'TPL-TCH', 'C01', 'follow', rev).json()['status_after'] == 'Applied'
    d = detail(client, b, 'TPL-TCH')
    stale = propose(client, b, 'TPL-TCH', 'C01', form_of(content_of(d), {'KRA-01': '35', 'KRA-02': '30'}), rev)
    assert stale.status_code == 409 and stale.json()['code'] == 'DR-05'
    same = propose(client, b, 'TPL-TCH', 'C01', form_of(content_of(d)), d['campus']['revision'])
    assert same.status_code == 409 and same.json()['code'] == 'BR-40.6'                   # trùng bản gốc
    assert client.get('/api/templates/TPL-DRAFT', headers=a).status_code == 403          # DR-04: campus never sees a Draft
