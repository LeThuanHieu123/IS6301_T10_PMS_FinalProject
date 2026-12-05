"""INC-3 menu 2.2 template bản gốc, create and save: default rubric per KPI line (TS-03.1, BR-04.1), weights required
more than 0 up to 100% (BR-02.1, TS-19.1, docs v26), save with short totals (BR-02.2, DR-03), every KRA checked inside
(BR-02.4, docs v26), only Active KPI can be added
(BR-01.1), KPI created inside the template (BR-03.3), two editors (DR-05), rights (PM-05)."""
import pytest
from conftest import login
from inc3_helpers import CAHR_C01, CHR, CHR_2, EMP, form_of, kpi_of, kra_of, new_kpi, three_kpi_template


@pytest.mark.ts('TS-03.1')
@pytest.mark.br('BR-04.1', 'BR-38.1')
@pytest.mark.req('TR-template.create_template>draft', 'TR-rubric.create_template_line>default', 'TR-rubric.create_template>default', 'PM-07')
def test_ts03_new_template_with_3_kpi_gets_default_rubric(client):
    r = client.post('/api/templates', json=three_kpi_template(), headers=login(client, CHR))
    assert r.status_code == 200, r.text
    d = r.json()
    assert (d['template_code'], d['status'], d['version'], d['revision']) == ('TPL-01', 'Draft', None, 1)   # no version before publish (0019 B3)
    rc = d['rubric_chung']                                                  # rubric chung of the template (CR-011)
    assert rc['rubric_status'] == 'Default' and [lv['range_from'] for lv in rc['rubric']] == [130, 115, 105, 100, 100, 95, 85, 75, 70, None]
    lines = [p for k in d['kras'] for p in k['kpis']]
    assert len(lines) == 3 and {p['rubric_status'] for p in lines} == {'Default'}
    assert all(len(p['rubric']) == 10 for p in lines)
    assert [lv['description'] for lv in lines[0]['rubric']] == [lv['description'] for lv in rc['rubric']]   # taken from it
    assert [lv['level_code'] for lv in lines[0]['rubric']] == ['1A', '1B', '2A', '2B', '3A', '3B', '4A', '4B', '5A', '5B']
    assert all('rubric' not in {kk for kk in k if kk != 'kpis'} for k in d['kras'])          # a KRA has no rubric
    assert set(d['allowed_actions']) == {'edit', 'edit_rubric', 'publish', 'delete'}
    hist = client.get('/api/templates/TPL-01/history', headers=login(client, CHR)).json()
    assert [h['event'] for h in hist] == ['Tạo template (Draft)']


@pytest.mark.ts('TS-19.1')
@pytest.mark.br('BR-02.1', 'BR-03.2', 'BR-03.3')
def test_ts19_weights_are_required_and_new_kpi_goes_to_the_library(client):
    h = login(client, CHR)
    form = {'template_name': 'Facilities Staff Template v2', 'designation_codes': [],
            'kras': [{'kra_code': 'KRA-07', 'kra_weight': None, 'kpis': [{'kpi_code': 'OPS-03', 'weight_in_kra': None}]}]}
    r = client.post('/api/templates', json=form, headers=h)
    assert r.status_code == 409 and r.json()['code'] == 'BR-02.1'
    assert 'Bắt buộc nhập trọng số KRA, lớn hơn 0%' in r.json()['fields']['kra.KRA-07.kra_weight']
    assert 'Bắt buộc' in r.json()['fields']['kpi.OPS-03.weight_in_kra']
    for bad in (101, -1, 33.333, 0):                                               # 0%: refused since docs v26 (DR-10)
        r = client.post('/api/templates', json={**form, 'kras': [{**form['kras'][0], 'kra_weight': bad}]}, headers=h)
        assert 'kra.KRA-07.kra_weight' in r.json()['fields']
    form['kras'][0].update(kra_weight=100, kpis=[{'kpi_code': 'OPS-03', 'weight_in_kra': 0},
                                                 {'new_kpi': new_kpi(), 'weight_in_kra': 100}])
    r = client.post('/api/templates', json=form, headers=h)                         # docs v26: a KPI at 0% is refused (DR-10)
    assert r.status_code == 409 and 'Trọng số KPI phải lớn hơn 0%' in r.json()['fields']['kpi.OPS-03.weight_in_kra']
    form['kras'][0]['kpis'][0]['weight_in_kra'], form['kras'][0]['kpis'][1]['weight_in_kra'] = 40, 60
    d = client.post('/api/templates', json=form, headers=h).json()
    assert kpi_of(d, 'OPS-03')['effective_weight'] == 40.0 and kpi_of(d, 'OPS-04')['effective_weight'] == 60.0
    new = kpi_of(d, 'OPS-04')
    assert (new['kpi_status'], new['rubric_status'], new['kpi_actions']) == ('Draft', 'Default', ['activate'])
    lib = client.get('/api/kpis/OPS-04', headers=h).json()
    assert (lib['status'], lib['kpi_name']) == ('Draft', 'Facility Request Closure') and 'weight' not in str(lib.keys())


def test_new_kpi_inside_a_template_is_checked_like_the_kpi_form(client):
    h = login(client, CHR)
    bad = new_kpi(progress_type='Number', cumulative='Y')
    assert client.post('/api/kpis/check', json=bad, headers=h).json()['code'] == 'BR-42.3'
    assert client.post('/api/kpis/check', json=new_kpi(), headers=h).json() == {'ok': True}
    form = three_kpi_template()
    form['kras'][1]['kpis'].append({'new_kpi': bad, 'weight_in_kra': 10})
    r = client.post('/api/templates', json=form, headers=h)
    assert r.status_code == 409 and 'new.KRA-09.1.cumulative' in r.json()['fields']


@pytest.mark.br('BR-01.1')
def test_only_active_kpi_can_be_added(client):
    h = login(client, CHR)
    form = three_kpi_template()
    form['kras'].append({'kra_code': 'KRA-03', 'kra_weight': 10, 'kpis': [{'kpi_code': 'COM-04', 'weight_in_kra': 100}]})
    r = client.post('/api/templates', json=form, headers=h)
    assert r.status_code == 409 and r.json()['code'] == 'BR-01.1'
    assert 'chỉ KPI Active' in r.json()['fields']['kpi.COM-04.kpi_code']
    form['kras'][-1]['kpis'] = [{'kpi_code': 'ACA-01', 'weight_in_kra': 100}]           # ACA-01 belongs to KRA-01
    assert 'thuộc KRA-01' in client.post('/api/templates', json=form, headers=h).json()['fields']['kpi.ACA-01.kpi_code']


@pytest.mark.br('BR-02.2', 'BR-02.4')
@pytest.mark.req('DR-03')
def test_short_totals_save_but_block_publish(client):
    h = login(client, CHR)
    d = client.get('/api/templates/TPL-DRAFT', headers=h).json()
    form = form_of(d, template_name='Facilities Staff Template (đang soạn)')
    r = client.put('/api/templates/TPL-DRAFT', json=form, headers=h)
    assert r.status_code == 200 and r.json()['kra_total'] == 80.0                       # saved with 80%
    assert r.json()['weight_problems'] == ['Tổng trọng số KRA 80%, cần 100%'] and 'publish' in r.json()['blocked']
    form = form_of(r.json())
    kra_of(form, 'KRA-07')['kpis'][0]['weight_in_kra'] = 50                             # KPI total of KRA-07 = 90%
    kra_of(form, 'KRA-09')['kpis'][0]['weight_in_kra'] = 10                             # KRA-09 10%: checked inside too (v26)
    d = client.put('/api/templates/TPL-DRAFT', json=form, headers=h).json()
    assert d['weight_problems'] == ['Tổng trọng số KRA 80%, cần 100%', 'KRA-07 Operational Excellence: tổng trọng số KPI 90%, cần 100%',
                                    'KRA-09 Values & Behaviour (V&B): tổng trọng số KPI 10%, cần 100%']


@pytest.mark.req('DR-05')
def test_second_editor_with_an_old_revision_is_refused(client):
    a, b = login(client, CHR), login(client, CHR_2)
    seen = client.get('/api/templates/TPL-DRAFT', headers=b).json()
    first = client.put('/api/templates/TPL-DRAFT', json=form_of(seen, template_name='Bản của A'), headers=a)
    assert first.status_code == 200 and first.json()['revision'] == seen['revision'] + 1
    late = client.put('/api/templates/TPL-DRAFT', json=form_of(seen, template_name='Bản của B'), headers=b)
    assert late.status_code == 409 and late.json()['code'] == 'DR-05' and 'Tải lại trang' in late.json()['message']
    assert client.post('/api/templates/TPL-DRAFT/publish', json={'revision': seen['revision']}, headers=b).json()['code'] == 'DR-05'
    assert client.get('/api/templates/TPL-DRAFT', headers=b).json()['template_name'] == 'Bản của A'


def test_lines_removed_and_added_keep_rubric_of_kept_lines(client):
    h = login(client, CHR)
    d = client.get('/api/templates/TPL-NAS', headers=h).json()
    form = form_of(d)
    kra_of(form, 'KRA-07')['kpis'] = [p for p in kra_of(form, 'KRA-07')['kpis'] if p['kpi_code'] != 'OPS-02']
    form['kras'] = [k for k in form['kras'] if k['kra_code'] != 'KRA-04']
    after = client.put('/api/templates/TPL-NAS', json=form, headers=h).json()
    assert [k['kra_code'] for k in after['kras']] == ['KRA-07', 'KRA-09']
    assert kpi_of(after, 'OPS-03')['rubric_status'] == 'Customized'                     # kept line keeps its rubric
    assert all(p['kpi_code'] != 'OPS-02' for k in after['kras'] for p in k['kpis'])


@pytest.mark.req('PM-05')
def test_who_sees_and_does_what_in_2_2(client):
    ch = login(client, CAHR_C01)
    rows = client.get('/api/templates', headers=ch).json()
    assert rows['rows'] == [] and not rows['can_create']                                # all Draft on reset (DR-04)
    assert client.post('/api/templates', json=three_kpi_template(), headers=ch).status_code == 403
    assert client.put('/api/templates/TPL-TCH', json={'template_name': 'x', 'revision': 1}, headers=ch).status_code == 403
    assert client.get('/api/templates', headers=login(client, EMP)).status_code == 403


@pytest.mark.req('PM-05')
def test_template_keeps_its_description(client):
    """CR-014 mục 3: Mô tả of a template (prototype field, decision 0014 B4), optional, at most 1,500 characters."""
    h = login(client, CHR)
    t = client.post('/api/templates', json=three_kpi_template(description='Dùng cho tổ cơ sở vật chất'), headers=h).json()
    assert t['description'] == 'Dùng cho tổ cơ sở vật chất'
    r = client.put(f'/api/templates/{t["template_code"]}', json=form_of(t, description='x' * 1501), headers=h)
    assert r.status_code == 409 and '1.500' in r.json()['fields']['description']
    ok = client.put(f'/api/templates/{t["template_code"]}', json=form_of(t, description=' '), headers=h)
    assert ok.status_code == 200 and ok.json()['description'] is None
