"""INC-4 revoke and new version of the bản gốc: TS-24.1, TS-24.3, TS-26.1, BR-38.4, BR-40.3 - 40.6, BR-41.4, BR-41.5,
BR-39.2, DR-07 (brief INC-04 AC-5, AC-6, AC-7)."""
import datetime as dt

import pytest
from conftest import login
from inc4_helpers import (
    CAHR_C01,
    CAHR_C02,
    CAHR_C03,
    CHR_004,
    CHR_011,
    apply,
    campus,
    content_of,
    detail,
    form_of,
    go,
    propose,
    requests_2026,
    version,
)
from sqlalchemy import select

from app.data.campus_tables import CampusRequest, CampusSnapshot
from app.data.system_tables import Notification
from app.data.template_tables import RubricLine


def _revoke(client, h, code):
    d = detail(client, h, code)
    return client.post(f'/api/templates/{code}/revoke', json={'revision': d['revision'], 'reason': 'Sửa rubric'}, headers=h)


def _v2(client, h, code: str, kpis: list[str]):
    """Corporate HR revokes (if still Published), edits the description of 1A of each KPI, publishes v2 (TS-24.3)."""
    if detail(client, h, code)['template_status'] == 'Published':
        assert _revoke(client, h, code).status_code == 200
    for k in kpis:
        d = detail(client, h, code)
        p = next(p for x in d['kras'] for p in x['kpis'] if p['kpi_code'] == k)
        lv = [{'level_code': x['level_code'], 'enabled': x['enabled'] == 'Y', 'range_from': x['range_from'],
               'description': x['description'] + (' (bản 2026)' if x['level_code'] == '1A' else '')} for x in p['rubric']]
        assert client.put(f'/api/templates/{code}/rubrics/{k}', json={'revision': d['revision'], 'levels': lv}, headers=h).status_code == 200
    d = detail(client, h, code)
    return client.post(f'/api/templates/{code}/publish', json={'revision': d['revision']}, headers=h)


@pytest.mark.ts('TS-24.1', 'TS-24.3')
@pytest.mark.br('BR-41.4', 'BR-38.4', 'BR-41.5')
@pytest.mark.req('TR-campus_template.revoke_template>revoked', 'TR-campus_request.revoke_template>withdrawn',
                 'TR-campus_template.publish_template>new<revoked')
def test_ts24_revoke_while_c03_waits_then_publish_v2(client, db):
    requests_2026(db)                                                     # 25/04/2026: the request of C03 is waiting
    chr_ = login(client, CHR_011)
    assert _revoke(client, chr_, 'TPL-TCH').status_code == 200
    rows = {c['org_code']: c['status'] for c in detail(client, chr_, 'TPL-TCH')['campuses']}
    assert rows == {'C01': 'Revoked', 'C02': 'Revoked', 'C03': 'Revoked', 'C04': 'Revoked', 'C05': 'Revoked'}   # v18 BR-41.4
    r = db.scalar(select(CampusRequest).where(CampusRequest.org_code == 'C03', CampusRequest.template_code == 'TPL-TCH'))
    assert (r.status, r.reviewed_by, r.review_comment) == ('Withdrawn', 'SYS', 'Corporate HR đã revoke template')
    told = db.scalars(select(Notification.recipient_emp).where(Notification.event_code == 'REQUEST_WITHDRAWN_BY_REVOKE'))
    assert sorted(told) == ['EMP-050', 'EMP-077']
    h1 = login(client, CAHR_C01)
    d = detail(client, h1, 'TPL-TCH')
    assert d['campus']['blocked']['propose'].startswith('Template đang Revoked') and d['campus']['allowed_actions'] == []
    blocked = propose(client, h1, 'TPL-TCH', 'C01', form_of(content_of(d), {'KRA-01': '35', 'KRA-02': '30'}), d['campus']['revision'])
    assert blocked.status_code == 409 and blocked.json()['code'] == 'BR-38.4'
    pub = _v2(client, login(client, CHR_004), 'TPL-TCH', ['ACA-02'])
    assert pub.status_code == 200 and pub.json()['version'] == 2
    assert {c['status'] for c in pub.json()['campuses']} == {'New'}
    assert {c['base_version'] for c in pub.json()['campuses']} == {1}      # bản đang dùng stays v1 until each campus acts


@pytest.mark.ts('TS-26.1')
@pytest.mark.br('BR-40.3', 'BR-40.4', 'BR-40.5', 'BR-39.2')
@pytest.mark.req('TR-campus_template.apply_campus_version>applied')
def test_ts26_theo_giu_on_tpl_tch_v2(client, db):
    requests_2026(db)
    go(db, dt.date(2026, 4, 26))
    assert _v2(client, login(client, CHR_004), 'TPL-TCH', ['ACA-02']).status_code == 200
    h1, h2 = login(client, CAHR_C01), login(client, CAHR_C02)
    c1 = campus(client, h1, 'TPL-TCH')
    assert [x['key'] for x in c1['changes']] == ['rubric:ACA-02'] and c1['changes'][0]['choices'] == ['Theo', 'Giữ']
    aca02 = next(p for k in detail(client, h1, 'TPL-TCH')['kras'] for p in k['kpis'] if p['kpi_code'] == 'ACA-02')
    assert aca02['changed'] is True                                         # icon only on ACA-02
    assert version(client, h1, 'TPL-TCH', 'C01', [], c1['revision']).json()['status_after'] == 'Applied'
    c2 = campus(client, h2, 'TPL-TCH')
    assert [x['key'] for x in c2['changes']] == ['rubric:ACA-02']          # COM-01 riêng of C02 not touched by v2
    chk = version(client, h2, 'TPL-TCH', 'C02', [], c2['revision'], check=True).json()
    assert (chk['needs_approval'], chk['status_after']) == (False, 'Applied')          # v19: Applied keeps the campus part
    assert version(client, h2, 'TPL-TCH', 'C02', [], c2['revision']).json()['status_after'] == 'Applied'
    c2 = campus(client, h2, 'TPL-TCH')
    assert (c2['base_version'], [x['key'] for x in c2['part']]) == (2, ['rubric:COM-01'])
    attr = version(client, h1, 'TPL-TCH', 'C01', ['attr:ACA-02'], campus(client, h1, 'TPL-TCH')['revision'])
    assert attr.status_code == 409                                          # nothing new to answer for C01 any more


@pytest.mark.ts('TS-26.1')
@pytest.mark.br('BR-40.5', 'BR-40.3')
def test_ts26_variant_v2_also_changes_com01_c02_keeps_it(client, db):
    requests_2026(db)
    go(db, dt.date(2026, 4, 26))
    assert _v2(client, login(client, CHR_004), 'TPL-TCH', ['ACA-02', 'COM-01']).status_code == 200
    h2 = login(client, CAHR_C02)
    c2 = campus(client, h2, 'TPL-TCH')
    assert [x['key'] for x in c2['changes']] == ['rubric:ACA-02', 'rubric:COM-01']
    assert c2['changes'][1]['current'].startswith('1A từ 4.6')           # value in force = the campus rubric
    out = version(client, h2, 'TPL-TCH', 'C02', ['rubric:COM-01'], c2['revision']).json()
    assert out['needs_approval'] and out['status_after'] == 'Waiting Approval'
    assert [(x['key'], x['note']) for x in out['lines']] == [('rubric:COM-01', 'Giữ giá trị đang dùng')]
    c2 = campus(client, h2, 'TPL-TCH')
    assert (c2['base_version'], c2['current']) == (1, 'v1 + phần riêng (1)')   # bản đang dùng still in force (BR-40.3)


@pytest.mark.br('BR-40.6', 'BR-39.2')
@pytest.mark.req('DR-07')
def test_apply_original_drops_the_campus_part_keeps_history(client, db):
    requests_2026(db)
    h2 = login(client, CAHR_C02)
    c2 = campus(client, h2, 'TPL-TCH')
    assert c2['allowed_actions'] == ['propose', 'apply_original']
    snaps = list(db.scalars(select(CampusSnapshot.id).where(CampusSnapshot.org_code == 'C02', CampusSnapshot.template_code == 'TPL-TCH')))
    assert apply(client, h2, 'TPL-TCH', 'C02', 'original', c2['revision']).json()['status_after'] == 'Applied'
    c2 = campus(client, h2, 'TPL-TCH')
    assert (c2['status'], c2['current'], c2['part']) == ('Applied', 'v1', [])
    assert db.scalars(select(RubricLine).where(RubricLine.scope == 'C02')).first() is None
    left = set(db.scalars(select(CampusSnapshot.id).where(CampusSnapshot.org_code == 'C02', CampusSnapshot.template_code == 'TPL-TCH')))
    assert set(snaps) < left                                               # the old bản đang dùng stays as history (DR-07)
    assert client.get('/api/campus-requests/REQ-001', headers=h2).json()['status'] == 'Approved'
    h3 = login(client, CAHR_C03)
    assert 'apply' not in campus(client, h3, 'TPL-TCH')['allowed_actions']   # Waiting Approval: no Apply
