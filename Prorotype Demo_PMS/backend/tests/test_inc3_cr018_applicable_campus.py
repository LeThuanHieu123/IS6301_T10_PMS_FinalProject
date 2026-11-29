"""CR-018 Cơ sở áp dụng of a template, Corporate HR side (decision 0018 B1, docs v18): required to Publish, only the
campuses it lists get New (BR-38.6, BR-38.9, TS-38.1), the same designation at the same campus in two templates does not
block Publish (DR-20; the overlap is the exception list of menu 3, BR-14.1, INC-5). Campus side: test_inc4_cr018_*."""
import pytest
from conftest import login
from inc3_helpers import CHR, form_of, kra_of, three_kpi_template
from inc4_helpers import CAHR_C01, CAHR_C02

from app.scenarios.inc2_cycle import open_2026


def _publish(client, h, code, rev):
    return client.post(f'/api/templates/{code}/publish', json={'revision': rev}, headers=h)


def _revoke(client, h, code, rev):
    return client.post(f'/api/templates/{code}/revoke', json={'revision': rev, 'reason': 'Đổi Cơ sở áp dụng'}, headers=h)


def _codes(client, h) -> list[str]:
    return [r['template_code'] for r in client.get('/api/templates', headers=h).json()['rows']]


@pytest.mark.ts('TS-38.1')
@pytest.mark.br('BR-38.6', 'BR-38.9')
@pytest.mark.req('TR-campus_template.publish_template>new')
def test_ts38_template_for_c01_c03_only(client, db):
    open_2026(db)                                    # v19: a campus gets the template New in the cycle it runs (decision 0022 B2)
    h = login(client, CHR)
    d = client.get('/api/templates/TPL-DRAFT', headers=h).json()
    assert d['applicable_campus_codes'] == ['C01', 'C03']                       # Template_Library v18
    form = form_of(d, applicable_campus_codes=[])
    kra_of(form, 'KRA-07')['kra_weight'] = 90                                   # 90 + 10 = 100%
    d = client.put('/api/templates/TPL-DRAFT', json=form, headers=h).json()
    assert d['publish_problems'] == ['Chọn ít nhất một campus ở Cơ sở áp dụng'] and 'publish' not in d['allowed_actions']
    no = _publish(client, h, 'TPL-DRAFT', d['revision'])
    assert no.status_code == 409 and no.json()['code'] == 'BR-38.6'
    d = client.put('/api/templates/TPL-DRAFT', json={**form, 'applicable_campus_codes': ['C01', 'C03'], 'revision': d['revision']},
                   headers=h).json()
    p = _publish(client, h, 'TPL-DRAFT', d['revision']).json()
    assert [(c['org_code'], c['status']) for c in p['campuses']] == [('C01', 'New'), ('C03', 'New')]
    assert 'TPL-DRAFT' in _codes(client, login(client, CAHR_C01))
    c02 = login(client, CAHR_C02)
    assert 'TPL-DRAFT' not in _codes(client, c02)
    hidden = client.get('/api/templates/TPL-DRAFT', headers=c02)
    assert hidden.status_code == 403 and hidden.json()['code'] == 'BR-38.9'
    assert len(_codes(client, h)) == 8                                         # Corporate HR sees every template (v20: TPL-LDR gone)


@pytest.mark.br('BR-38.9')
def test_applicable_campus_must_be_an_active_campus(client):
    h = login(client, CHR)
    r = client.post('/api/templates', json=three_kpi_template(applicable_campus_codes=['C01', 'HQ']), headers=h)
    assert r.status_code == 409 and r.json()['fields']['applicable_campus_codes'] == 'Chỉ chọn campus đang hoạt động'


@pytest.mark.req('DR-20')
def test_same_designation_same_campus_does_not_block_publish(client):
    h = login(client, CHR)                                                     # TPL-TCH (DES-TCH) applies to C05 too once published
    d = client.post('/api/templates', json=three_kpi_template(designation_codes=['DES-TCH'], applicable_campus_codes=['C05']),
                    headers=h).json()
    assert d['publish_problems'] == []
    assert _publish(client, h, d['template_code'], d['revision']).status_code == 200   # the overlap is handled in menu 3 (INC-5)
