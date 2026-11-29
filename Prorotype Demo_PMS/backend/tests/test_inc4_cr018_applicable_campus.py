"""CR-018 Cơ sở áp dụng of a template, campus side (decision 0018 B1, docs v18): Campus HR sees only the templates of
his campus (BR-38.9, TS-38.2); a campus taken out stays Revoked and keeps its history, and comes back New with its
bản đang dùng (BR-38.10, BR-41.5)."""
import pytest
from conftest import login
from inc3_helpers import ALL_CAMPUS, CHR, form_of, kra_of
from inc4_helpers import CAHR_C01, CAHR_C02, CAHR_C05, detail, requests_2026
from sqlalchemy import select

from app.data.template_tables import CampusTemplate


def _publish(client, h, code, rev):
    return client.post(f'/api/templates/{code}/publish', json={'revision': rev}, headers=h)


def _revoke(client, h, code, rev):
    return client.post(f'/api/templates/{code}/revoke', json={'revision': rev, 'reason': 'Đổi Cơ sở áp dụng'}, headers=h)


def _codes(client, h) -> list[str]:
    return [r['template_code'] for r in client.get('/api/templates', headers=h).json()['rows']]


@pytest.mark.ts('TS-38.2')
@pytest.mark.br('BR-38.9@INC-4')
def test_ts38_campus_hr_sees_only_the_templates_of_his_campus(client):
    h = login(client, CHR)
    d = client.get('/api/templates/TPL-DRAFT', headers=h).json()             # Cơ sở áp dụng C01, C03
    form = form_of(d)
    kra_of(form, 'KRA-07')['kra_weight'] = 90
    d = client.put('/api/templates/TPL-DRAFT', json=form, headers=h).json()
    assert _publish(client, h, 'TPL-DRAFT', d['revision']).status_code == 200
    assert 'TPL-DRAFT' in _codes(client, login(client, CAHR_C01))
    c02 = login(client, CAHR_C02)
    assert 'TPL-DRAFT' not in _codes(client, c02)
    hidden = client.get('/api/templates/TPL-DRAFT', headers=c02)
    assert hidden.status_code == 403 and hidden.json()['code'] == 'BR-38.9'
    assert len(_codes(client, h)) == 8


@pytest.mark.br('BR-38.10', 'BR-41.5')
def test_campus_taken_out_stays_revoked_then_comes_back(client, db):
    requests_2026(db)                                                         # 25/04/2026: C05 has REQ-004 (Withdrawn) on TPL-NAS
    h = login(client, CHR)
    d = _revoke(client, h, 'TPL-NAS', detail(client, h, 'TPL-NAS')['revision']).json()
    d = client.put('/api/templates/TPL-NAS', json=form_of(d, applicable_campus_codes=['C01', 'C02', 'C03', 'C04']), headers=h).json()
    v2 = _publish(client, h, 'TPL-NAS', d['revision']).json()
    assert {c['org_code']: c['status'] for c in v2['campuses']} == {'C01': 'New', 'C02': 'New', 'C03': 'New', 'C04': 'New', 'C05': 'Revoked'}
    c05 = login(client, CAHR_C05)
    assert 'TPL-NAS' not in _codes(client, c05)
    tab = client.get('/api/campus-requests', headers=c05).json()                # his old request is still there, read only
    assert [r['req_code'] for g in tab['groups'] for r in g['requests']] == ['REQ-004']
    assert tab['groups'][0]['template_open'] is False                           # name only, no link (page answers 403)
    assert client.get('/api/campus-requests/REQ-004', headers=c05).json()['template_open'] is False
    hist = client.get('/api/templates/TPL-NAS/history', headers=h).json()
    assert ('Cơ sở áp dụng', 'C01, C02, C03, C04, C05', 'C01, C02, C03, C04') in [(c['item'], c['old'], c['new']) for x in hist for c in x['changes']]
    d = _revoke(client, h, 'TPL-NAS', v2['revision']).json()
    d = client.put('/api/templates/TPL-NAS', json=form_of(d, applicable_campus_codes=ALL_CAMPUS), headers=h).json()
    v3 = _publish(client, h, 'TPL-NAS', d['revision']).json()
    assert {c['status'] for c in v3['campuses']} == {'New'}
    ct = db.scalar(select(CampusTemplate).where(CampusTemplate.template_code == 'TPL-NAS', CampusTemplate.org_code == 'C05'))
    assert ct.base_version == 1 and ct.current_snapshot_id is not None            # bản đang dùng kept (BR-40.3)
    assert 'TPL-NAS' in _codes(client, c05)
