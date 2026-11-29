"""INC-3 menu 2.1 KRA - KPI library: create (Draft) and codes (DR-44), save checks, BR-42.3 (TS-29.2) and BR-42.4 (TS-29.3), lock while in a
Published template (BR-42.2, TS-29.1), activate / inactivate, who sees and does what (PM-04, BR-42.1)."""
import pytest
from conftest import login
from inc3_helpers import CAHR_C01, CHR, EMP, L1, kpi_of, levels_of, new_kpi, publish_2026, three_kpi_template


@pytest.mark.req('TR-kpi.create_kpi>draft', 'DR-44@INC-3')
def test_new_kpi_is_draft_and_its_code_follows_the_kra(client):
    h = login(client, CHR)
    r = client.post('/api/kpis', json=new_kpi(kra_code='KRA-04', kpi_name='Mentoring Hours', unit='giờ'), headers=h)
    assert r.status_code == 200, r.text
    assert (r.json()['kpi_code'], r.json()['status'], r.json()['kra_code']) == ('COM-05', 'Draft', 'KRA-04')   # docx 7.1 example
    assert client.post('/api/kpis', json=new_kpi(), headers=h).json()['kpi_code'] == 'OPS-04'
    assert client.post('/api/kpis', json=new_kpi(kra_code='KRA-06'), headers=h).json()['kpi_code'] == 'ADM-03'  # lowest: ADM-01
    kra = client.post('/api/kras', json={'kra_name': 'Digital Learning'}, headers=h)
    assert (kra.json()['kra_code'], kra.json()['status']) == ('KRA-10', 'Active')
    assert client.post('/api/kpis', json=new_kpi(kra_code='KRA-10'), headers=h).json()['kpi_code'] == 'KPI-01'


@pytest.mark.req('DR-44@INC-3')
def test_template_code_is_made_by_the_system_and_never_given_again(client):
    h = login(client, CHR)
    first = client.post('/api/templates', json=three_kpi_template(), headers=h).json()
    assert first['template_code'] == 'TPL-01'
    client.delete(f'/api/templates/TPL-01?revision={first["revision"]}', headers=h)
    assert client.post('/api/templates', json=three_kpi_template(), headers=h).json()['template_code'] == 'TPL-02'


@pytest.mark.parametrize('over, field, words', [
    ({'kpi_name': ' '}, 'kpi_name', 'bắt buộc'),
    ({'description': ''}, 'description', 'bắt buộc'),
    ({'target': None}, 'target', 'bắt buộc'),
    ({'target': 0}, 'target', 'lớn hơn 0'),
    ({'achievement_input': 'Automation', 'data_source': ''}, 'data_source', 'nguồn dữ liệu'),
    ({'progress_type': 'Ratio'}, 'progress_type', 'Percentage hoặc Number'),
    ({'kra_code': 'KRA-99'}, 'kra_code', 'Chọn KRA'),
])
def test_each_bad_value_is_refused_under_its_field(client, over, field, words):
    r = client.post('/api/kpis', json=new_kpi(**over), headers=login(client, CHR))
    assert r.status_code == 409 and words in r.json()['fields'][field]


@pytest.mark.ts('TS-29.2')
@pytest.mark.br('BR-42.3')
def test_ts29_2_cumulative_only_for_percentage(client):
    h = login(client, CHR)
    r = client.post('/api/kpis', json=new_kpi(progress_type='Number', cumulative='Y', unit='điểm / 5', target=4), headers=h)
    assert r.status_code == 409 and r.json()['code'] == 'BR-42.3'
    assert 'Chỉ KPI cách đo Percentage' in r.json()['fields']['cumulative']
    ok = client.post('/api/kpis', json=new_kpi(cumulative='Y'), headers=h)
    assert ok.status_code == 200 and ok.json()['cumulative'] == 'Y'
    aca03 = client.get('/api/kpis/ACA-03', headers=h).json()             # Number, target 0.5: cannot become cumulative
    r = client.put('/api/kpis/ACA-03', json={**aca03, 'cumulative': 'Y'}, headers=h)
    assert r.status_code == 409 and r.json()['code'] == 'BR-42.3'



@pytest.mark.ts('TS-29.3')
@pytest.mark.br('BR-42.4')
@pytest.mark.req('DR-48')
def test_ts29_3_lower_is_better_only_for_percentage(client):
    """G4.3 Q2, CR-012: rubric puts 1A on the highest numbers (BR-08.1), so a KPI Number cannot be "lower is better"."""
    h = login(client, CHR)
    safety = new_kpi(kpi_name='Safety Incidents', unit='sự cố', progress_type='Number', direction='Lower', target=2)
    r = client.post('/api/kpis', json=safety, headers=h)
    assert r.status_code == 409 and r.json()['code'] == 'BR-42.4'
    assert 'KPI cách đo Number chỉ có chiều tốt Higher' in r.json()['fields']['direction']
    assert client.post('/api/kpis/check', json=safety, headers=h).json()['code'] == 'BR-42.4'   # "Tạo KPI mới" in a template
    ok = client.post('/api/kpis', json={**safety, 'progress_type': 'Percentage'}, headers=h)
    assert ok.status_code == 200 and (ok.json()['progress_type'], ok.json()['direction']) == ('Percentage', 'Lower')
    code = ok.json()['kpi_code']
    kpi = client.get(f'/api/kpis/{code}', headers=h).json()
    r = client.put(f'/api/kpis/{code}', json={**kpi, 'progress_type': 'Number'}, headers=h)   # Lower KPI turned into Number
    assert r.status_code == 409 and r.json()['code'] == 'BR-42.4'
    higher = client.post('/api/kpis', json={**safety, 'kpi_name': 'Safety Drills', 'direction': 'Higher'}, headers=h)
    assert higher.status_code == 200 and higher.json()['progress_type'] == 'Number'


@pytest.mark.br('BR-42.1')
@pytest.mark.req('TR-kpi.activate_kpi>active', 'TR-kpi.inactivate_kpi>inactive')
def test_inactive_kpi_is_switched_on_again(client):
    """Decision 0014 B2 (CR-014 mục 1): on / off is the normal management of the library. ACA-06 is Inactive with the
    target the seed fills (80, B3); Kích hoạt makes it Active with the same attributes, Hủy kích hoạt turns it off again."""
    h = login(client, CHR)
    aca06 = client.get('/api/kpis/ACA-06', headers=h).json()
    assert (aca06['status'], aca06['target'], aca06['addable']) == ('Inactive', 80, False)
    assert 'activate' in aca06['allowed_actions'] and 'activate' not in aca06['blocked']
    on = client.post('/api/kpis/ACA-06/activate', headers=h)
    assert on.status_code == 200 and on.json()['status'] == 'Active' and on.json()['addable']
    same = ('kpi_name', 'target', 'progress_type', 'direction')                       # same code, same attributes
    assert {k: on.json()[k] for k in same} == {k: aca06[k] for k in same}
    assert 'inactivate' in on.json()['allowed_actions'] and 'activate' not in on.json()['allowed_actions']
    off = client.post('/api/kpis/ACA-06/inactivate', headers=h)                      # in no template
    assert off.status_code == 200 and off.json()['status'] == 'Inactive'
    assert client.post('/api/kpis/ACA-06/activate', headers=login(client, CAHR_C01)).status_code == 403   # Campus HR only reads (BR-42.1)


@pytest.mark.ts('TS-29.1')
@pytest.mark.br('BR-42.2', 'BR-42.1')
def test_ts29_1_kpi_in_published_templates_is_locked(client, db):
    publish_2026(db)
    h = login(client, CHR)
    aca01 = client.get('/api/kpis/ACA-01', headers=h).json()
    assert [t['template_code'] for t in aca01['templates']] == ['TPL-AST', 'TPL-COOR', 'TPL-SRT', 'TPL-TCH']
    assert set(aca01['locked_fields']) == {'target', 'progress_type', 'direction', 'cumulative', 'achievement_input'}
    r = client.put('/api/kpis/ACA-01', json={**aca01, 'target': 85}, headers=h)
    assert r.status_code == 409 and r.json()['code'] == 'BR-42.2'
    assert 'TPL-AST, TPL-COOR, TPL-SRT, TPL-TCH' in r.json()['fields']['target']
    assert 'inactivate' not in aca01['allowed_actions'] and 'TPL-TCH' in aca01['blocked']['inactivate']
    r = client.post('/api/kpis/ACA-01/inactivate', headers=h)
    assert r.status_code == 409 and r.json()['code'] == 'BR-42.2'
    ok = client.put('/api/kpis/ACA-01', json={**aca01, 'description': 'Điểm phiếu dự giờ (thang 100)'}, headers=h)
    assert ok.status_code == 200 and ok.json()['target'] == 80                     # name / description / unit still editable
    ch = login(client, CAHR_C01)                                                   # Campus HR opens ACA-01: read only
    seen = client.get('/api/kpis/ACA-01', headers=ch)
    assert seen.status_code == 200 and seen.json()['allowed_actions'] == []
    assert client.put('/api/kpis/ACA-01', json={**aca01, 'target': 85}, headers=ch).status_code == 403


@pytest.mark.req('TR-kpi.activate_kpi>active', 'TR-kpi.inactivate_kpi>inactive')
def test_draft_kpi_is_activated_and_its_target_is_never_empty(client):
    """CR-014 mục 2: target is required (Data_Dictionary); COM-04 (Draft) has the target the seed fills (4)."""
    h = login(client, CHR)
    com04 = client.get('/api/kpis/COM-04', headers=h).json()
    assert (com04['target'], com04['status']) == (4, 'Draft') and 'activate' in com04['allowed_actions']
    assert client.put('/api/kpis/COM-04', json={**com04, 'target': None}, headers=h).json()['fields']['target'] == 'Target bắt buộc'
    on = client.post('/api/kpis/COM-04/activate', headers=h)
    assert on.status_code == 200 and on.json()['status'] == 'Active'
    off = client.post('/api/kpis/COM-04/inactivate', headers=h)                    # in no template
    assert off.status_code == 200 and off.json()['status'] == 'Inactive'
    assert client.post('/api/kpis/COM-04/inactivate', headers=h).status_code == 409  # already Inactive


def test_kra_of_a_kpi_is_chosen_once(client):
    h = login(client, CHR)
    d = client.get('/api/kpis/OPS-03', headers=h).json()
    r = client.put('/api/kpis/OPS-03', json={**d, 'kra_code': 'KRA-03'}, headers=h)
    assert r.status_code == 409 and 'một lần lúc tạo' in r.json()['fields']['kra_code']


@pytest.mark.req('PM-04')
def test_who_sees_and_does_what_in_2_1(client):
    ch = login(client, CAHR_C01)
    rows = client.get('/api/kpis', headers=ch).json()
    assert len(rows['rows']) == 22 and {r['status'] for r in rows['rows']} == {'Active'} and not rows['can_create']
    assert client.get('/api/kpis/COM-04', headers=ch).status_code == 403
    aca01 = client.get('/api/kpis/ACA-01', headers=ch).json()                # its 4 templates are Draft on reset (DR-04)
    assert (aca01['templates'], aca01['template_count']) == ([], 0)
    assert client.post('/api/kpis', json=new_kpi(), headers=ch).status_code == 403
    assert client.post('/api/kras', json={'kra_name': 'X'}, headers=ch).status_code == 403
    assert len(client.get('/api/kras', headers=ch).json()['rows']) == 9
    for user in (L1, EMP):
        h = login(client, user)
        assert client.get('/api/kpis', headers=h).status_code == 403
        assert client.get('/api/kras', headers=h).status_code == 403


def _ranges(d: dict, code: str = 'OPS-03') -> list[tuple]:
    return [(lv['range_from'], lv['range_to'], lv['enabled']) for lv in kpi_of(d, code)['rubric']]


def test_kpi_change_follows_only_rubrics_whose_ranges_are_all_default(client):
    """G4.3 F1, F5: target / progress type of a KPI changed in 2.1. Template lines read target from the KPI; the default
    range (BR-05.1) follows only where all 10 ranges are still default; a rubric whose range Corporate HR changed keeps
    its 10 levels, so ranges stay continuous (BR-08.1). Each template touched gets a new revision (DR-05)."""
    h = login(client, CHR)
    one = client.post('/api/templates', json=three_kpi_template(), headers=h).json()                  # TPL-01: OPS-03 Default
    two = client.post('/api/templates', json=three_kpi_template(template_name='Facilities B'), headers=h).json()
    lv = levels_of(two, 'OPS-03')
    lv[0]['range_from'] = 5                                                                             # only 1A: 5.46 → 5
    two = client.put('/api/templates/TPL-02/rubrics/OPS-03', json={'revision': two['revision'], 'levels': lv}, headers=h).json()
    nas = client.get('/api/templates/TPL-NAS', headers=h).json()                 # OPS-03 range customized (Rubric_Custom)
    before = {d['template_code']: (d['revision'], _ranges(d)) for d in (one, two, nas)}
    ops = client.get('/api/kpis/OPS-03', headers=h).json()                       # Number, target 4.2
    assert client.put('/api/kpis/OPS-03', json={**ops, 'target': 4}, headers=h).status_code == 200
    now = {c: client.get(f'/api/templates/{c}', headers=h).json() for c in before}
    line = kpi_of(now['TPL-01'], 'OPS-03')
    assert (line['target'], line['rubric_status']) == (4.0, 'Default')
    assert _ranges(now['TPL-01'])[:5] == [(5.2, None, 'Y'), (4.6, 5.2, 'Y'), (4.2, 4.6, 'Y'), (4.0, 4.2, 'Y'), (4.0, 4.0, 'Y')]
    for code in ('TPL-02', 'TPL-NAS'):                                            # range changed by Corporate HR: kept
        assert kpi_of(now[code], 'OPS-03')['target'] == 4.0 and _ranges(now[code]) == before[code][1]
        assert not any('Rubric sai' in m for m in now[code]['publish_problems'])
    assert {c: d['revision'] for c, d in now.items()} == {c: rev + 1 for c, (rev, _) in before.items()}
    ops = client.get('/api/kpis/OPS-03', headers=h).json()
    assert client.put('/api/kpis/OPS-03', json={**ops, 'progress_type': 'Percentage'}, headers=h).status_code == 200
    assert _ranges(client.get('/api/templates/TPL-01', headers=h).json())[0] == (130.0, None, 'Y')     # Rating_Scale
    assert _ranges(client.get('/api/templates/TPL-NAS', headers=h).json()) == before['TPL-NAS'][1]


def test_publish_blocks_a_stored_rubric_whose_to_is_not_the_from_above(client, db):
    """G4.3 F1: the range rule at Publish also checks `to` of each level = from of the level above (BR-08.1, BR-38.6)."""
    from sqlalchemy import select

    from app.data.template_tables import RubricLine
    x = db.scalar(select(RubricLine).where(RubricLine.template_code == 'TPL-NAS', RubricLine.kpi_code == 'OPS-03',
                                           RubricLine.level_code == '3B'))
    x.range_to = 4.1                                                              # 3A from is 4.2: a hole 4.1 - 4.2
    db.flush()
    d = client.get('/api/templates/TPL-NAS', headers=login(client, CHR)).json()
    assert 'Rubric sai quy tắc range: OPS-03' in d['publish_problems'] and 'publish' not in d['allowed_actions']
