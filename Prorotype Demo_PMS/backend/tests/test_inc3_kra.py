"""INC-3 menu 2.1 KRA on / off (decision 0014 B2, CR-014 mục 1): Kích hoạt / Hủy kích hoạt like a KPI; blocked while a
KPI of the KRA sits in a Published template (BR-42.2); an Inactive KRA takes no new KPI, cannot be added to a template and
holds the Publish of a template that has it."""
import pytest
from conftest import login
from inc3_helpers import CAHR_C01, CHR, new_kpi, publish_2026, three_kpi_template


@pytest.mark.br('BR-42.1')
@pytest.mark.req('TR-kra.create_kra>active', 'TR-kra.inactivate_kra>inactive', 'TR-kra.activate_kra>active')
def test_kra_is_switched_off_and_on(client):
    h = login(client, CHR)
    kra = client.post('/api/kras', json={'kra_name': 'Digital Learning'}, headers=h).json()
    assert (kra['kra_code'], kra['status']) == ('KRA-10', 'Active') and 'inactivate' in kra['allowed_actions']
    kpi = client.post('/api/kpis', json=new_kpi(kra_code='KRA-10'), headers=h).json()          # KPI-01, Draft
    off = client.post('/api/kras/KRA-10/inactivate', headers=h)
    assert off.status_code == 200 and off.json()['status'] == 'Inactive' and 'activate' in off.json()['allowed_actions']
    r = client.post('/api/kpis', json=new_kpi(kra_code='KRA-10'), headers=h)
    assert r.status_code == 409 and 'KRA Active' in r.json()['fields']['kra_code']                # no new KPI in it
    blocked = client.get(f'/api/kpis/{kpi["kpi_code"]}', headers=h).json()['blocked']['activate']
    assert 'kích hoạt KRA trước' in blocked
    assert client.post('/api/kras/KRA-10/inactivate', headers=h).status_code == 409             # already Inactive
    on = client.post('/api/kras/KRA-10/activate', headers=h)
    assert on.status_code == 200 and on.json()['status'] == 'Active'
    assert client.post(f'/api/kpis/{kpi["kpi_code"]}/activate', headers=h).status_code == 200
    assert client.post('/api/kras/KRA-10/activate', headers=login(client, CAHR_C01)).status_code == 403   # Campus HR reads


@pytest.mark.br('BR-42.2')
def test_kra_with_a_kpi_in_a_published_template_stays_on(client, db):
    publish_2026(db)
    h = login(client, CHR)
    kra01 = next(k for k in client.get('/api/kras', headers=h).json()['rows'] if k['kra_code'] == 'KRA-01')
    assert 'inactivate' not in kra01['allowed_actions'] and 'TPL-TCH' in kra01['blocked']['inactivate']
    r = client.post('/api/kras/KRA-01/inactivate', headers=h)
    assert r.status_code == 409 and r.json()['code'] == 'BR-42.2'


@pytest.mark.br('BR-38.6')
def test_inactive_kra_is_not_added_and_holds_publish(client):
    h = login(client, CHR)
    t = client.post('/api/templates', json=three_kpi_template(), headers=h).json()             # KRA-07 + KRA-09, both 100%
    assert 'publish' in t['allowed_actions']
    assert client.post('/api/kras/KRA-07/inactivate', headers=h).status_code == 200            # templates are Draft on reset
    held = client.get(f'/api/templates/{t["template_code"]}', headers=h).json()
    assert 'publish' not in held['allowed_actions'] and 'KRA chưa Active: KRA-07' in held['blocked']['publish']
    form = three_kpi_template(template_name='Second Facilities Template')
    r = client.post('/api/templates', json=form, headers=h)
    assert r.status_code == 409 and 'chỉ KRA Active' in r.json()['fields']['kra.KRA-07.kra_code']
