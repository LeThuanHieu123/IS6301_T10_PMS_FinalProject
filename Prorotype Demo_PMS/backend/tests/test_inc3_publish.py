"""INC-3 Publish / Revoke / delete of a template bản gốc (BR-38, TS-06.1, TS-25.1): conditions of Publish, version, campus
rows New / Revoked, edit while Revoked, delete, History; what Campus HR sees (DR-04)."""
import pytest
from conftest import login
from inc3_helpers import CAHR_C01, CHR, form_of, kpi_of, kra_of, levels_of, publish_2026, three_kpi_template

from app.scenarios.inc2_cycle import open_2026


def _publish(client, h, code, rev):
    return client.post(f'/api/templates/{code}/publish', json={'revision': rev}, headers=h)


def _revoke(client, h, code, rev, reason='Sửa trọng số'):
    return client.post(f'/api/templates/{code}/revoke', json={'revision': rev, 'reason': reason}, headers=h)


@pytest.mark.ts('TS-06.1')
@pytest.mark.br('BR-02.2', 'BR-38.6')
def test_ts06_draft_with_80_percent_saves_but_cannot_publish(client):
    h = login(client, CHR)
    d = client.get('/api/templates/TPL-DRAFT', headers=h).json()
    saved = client.put('/api/templates/TPL-DRAFT', json=form_of(d), headers=h)
    assert saved.status_code == 200 and saved.json()['status'] == 'Draft'
    assert saved.json()['blocked']['publish'] == 'Chưa publish được: Tổng trọng số KRA 80%, cần 100%'
    r = _publish(client, h, 'TPL-DRAFT', saved.json()['revision'])
    assert r.status_code == 409 and r.json()['code'] == 'BR-02.2' and 'Tổng trọng số KRA 80%' in r.json()['message']


@pytest.mark.ts('TS-25.1')
@pytest.mark.br('BR-38.7', 'BR-38.6')
@pytest.mark.req('TR-template.publish_template>published', 'TR-template.revoke_template>revoked', 'TR-template.delete_template>x_a<revoked', 'PM-06')
def test_ts25_fix_weights_publish_revoke_delete(client, db):
    open_2026(db)                                    # v19: a campus gets the template New in the cycle it runs (decision 0022 B2)
    h = login(client, CHR)
    d = client.get('/api/templates/TPL-DRAFT', headers=h).json()
    form = form_of(d)
    kra_of(form, 'KRA-07')['kra_weight'] = 90                          # 90 + 10 = 100%
    d = client.put('/api/templates/TPL-DRAFT', json=form, headers=h).json()
    assert d['publish_problems'] == [] and 'publish' in d['allowed_actions']
    p = _publish(client, h, 'TPL-DRAFT', d['revision'])
    assert p.status_code == 200, p.text
    assert (p.json()['status'], p.json()['version'], p.json()['published_by']) == ('Published', 1, 'Phạm Đức Long')
    assert [c['org_code'] for c in p.json()['campuses']] == ['C01', 'C03']               # Cơ sở áp dụng of TPL-DRAFT (v18)
    assert 'delete' not in p.json()['allowed_actions']
    assert _revoke(client, h, 'TPL-DRAFT', p.json()['revision'], reason=' ').json()['fields']['reason']
    rv = _revoke(client, h, 'TPL-DRAFT', p.json()['revision']).json()
    assert (rv['status'], rv['revoke_reason'], rv['revoked_by']) == ('Revoked', 'Sửa trọng số', 'Phạm Đức Long')
    assert {c['status'] for c in rv['campuses']} == {'Revoked'} and 'delete' in rv['allowed_actions']
    gone = client.delete(f'/api/templates/TPL-DRAFT?revision={rv["revision"]}', headers=h)
    assert gone.status_code == 200 and client.get('/api/templates/TPL-DRAFT', headers=h).status_code == 404


@pytest.mark.br('BR-38.1', 'BR-38.7')
@pytest.mark.req('TR-template.delete_template>x_a')
def test_draft_can_be_deleted_published_cannot(client, db):
    h = login(client, CHR)
    new = client.post('/api/templates', json=three_kpi_template(), headers=h).json()
    assert client.delete(f'/api/templates/TPL-01?revision={new["revision"]}', headers=h).status_code == 200
    publish_2026(db)
    tch = client.get('/api/templates/TPL-TCH', headers=h).json()
    r = client.delete(f'/api/templates/TPL-TCH?revision={tch["revision"]}', headers=h)
    assert r.status_code == 409 and 'Revoke trước' in r.json()['message']


@pytest.mark.br('BR-38.2', 'BR-38.3', 'BR-38.6')
@pytest.mark.req('TR-template.publish_template>published<revoked')
def test_published_is_locked_revoked_is_edited_and_publish_again_is_v2(client, db):
    publish_2026(db)
    h = login(client, CHR)
    d = client.get('/api/templates/TPL-TCH', headers=h).json()
    r = client.put('/api/templates/TPL-TCH', json=form_of(d), headers=h)
    assert r.status_code == 409 and r.json()['code'] == 'BR-38.2'
    d = _revoke(client, h, 'TPL-TCH', d['revision'], reason='Sửa description ACA-02').json()
    lv = levels_of(d, 'ACA-02')
    lv[0]['description'] = 'Nộp đúng hạn mọi giáo án và bài kiểm tra, có góp ý cải tiến được tổ chuyên môn áp dụng'
    d = client.put('/api/templates/TPL-TCH/rubrics/ACA-02', json={'revision': d['revision'], 'levels': lv}, headers=h).json()
    form = form_of(d)
    kra_of(form, 'KRA-01')['kra_weight'], kra_of(form, 'KRA-02')['kra_weight'] = 35, 30
    d = client.put('/api/templates/TPL-TCH', json=form, headers=h).json()
    assert (d['status'], d['version'], d['shown_version']) == ('Revoked', 1, None)             # stays Revoked (BR-38.3)
    ch = login(client, CAHR_C01)
    seen = client.get('/api/templates/TPL-TCH', headers=ch).json()                             # campus sees v1, not the edits
    assert (seen['status'], seen['shown_version'], kra_of(seen, 'KRA-01')['kra_weight']) == ('Revoked', 1, 30.0)
    assert [c['org_code'] for c in seen['campuses']] == ['C01']
    v2 = _publish(client, h, 'TPL-TCH', d['revision']).json()
    assert (v2['status'], v2['version'], v2['revoke_reason']) == ('Published', 2, None)
    assert {(c['status'], c['base_version']) for c in v2['campuses']} == {('New', 1)}          # base version kept (BR-40.3)
    hist = client.get('/api/templates/TPL-TCH/history', headers=h).json()
    assert [x['event'] for x in hist] == ['Publish v1', 'Revoke (Published → Revoked)', 'Publish v2']
    assert hist[1]['reason'] == 'Sửa description ACA-02'
    items = {c['item']: (c['old'], c['new']) for c in hist[2]['changes']}
    assert items['Trọng số KRA-01'] == ('30%', '35%') and items['Trọng số KRA-02'] == ('35%', '30%')
    assert items['Rubric ACA-02'] == (None, 'description 1A')
    assert kpi_of(client.get('/api/templates/TPL-TCH', headers=ch).json(), 'ACA-03')['effective_weight'] == 18.0   # 30 × 60 in v2


def test_publish_needs_every_kpi_active(client):
    h = login(client, CHR)
    form = three_kpi_template()
    form['kras'][1]['kpis'] = [{'new_kpi': {'kra_code': 'KRA-09', 'kpi_name': 'Initiative', 'description': 'Phiếu hành vi',
                                            'unit': 'điểm / 5', 'progress_type': 'Number', 'direction': 'Higher', 'cumulative': 'N',
                                            'target': 4, 'achievement_input': 'Manual'}, 'weight_in_kra': 100}]
    d = client.post('/api/templates', json=form, headers=h).json()
    assert d['publish_problems'] == ['KPI chưa Active: VB-05 (Draft)']
    r = _publish(client, h, d['template_code'], d['revision'])
    assert r.status_code == 409 and r.json()['code'] == 'BR-38.6'
    client.post('/api/kpis/VB-05/activate', headers=h)
    d = client.get(f'/api/templates/{d["template_code"]}', headers=h).json()
    assert _publish(client, h, d['template_code'], d['revision']).status_code == 200


@pytest.mark.req('DR-04')
def test_campus_hr_never_sees_a_draft_template(client, db):
    ch = login(client, CAHR_C01)
    assert client.get('/api/templates/TPL-TCH', headers=ch).json()['code'] == 'DR-04'
    publish_2026(db)
    rows = client.get('/api/templates', headers=ch).json()['rows']
    assert len(rows) == 7 and 'TPL-DRAFT' not in {r['template_code'] for r in rows}          # v20 (CR-023): TPL-LDR gone
    assert {(r['status'], r['template_status']) for r in rows} == {('New', 'Published')}         # status of campus C01
    assert client.get('/api/templates/TPL-DRAFT', headers=ch).status_code == 403
    assert client.get('/api/templates/TPL-DRAFT/history', headers=ch).status_code == 403
