"""INC-3 rubric chung of a template bản gốc (CR-011, decision 0011 A1, DR-47): made with the template (BR-04.1); edit it
and every KPI line still Default follows, customized lines keep theirs (BR-06.1, TS-05.1); Reset To Default of a KPI goes
back to the rubric chung, of the rubric chung back to Rating_Scale (BR-07.1); KPI Number takes % × target (BR-05.1); a
KPI added later takes it; Draft / Revoked only, Corporate HR only (PM-08); History of a new version."""
import pytest
from conftest import login
from inc3_helpers import CAHR_C01, CHR, form_of, kpi_of, kra_of, publish_2026, three_kpi_template

SCALE = [130, 115, 105, 100, 100, 95, 85, 75, 70, None]       # Rating_Scale, % of target
AST = [120, 110, 103, 100, 100, 92, 82, 72, 65, None]         # rubric chung of TPL-AST (Rubric_Custom), 1A off
FOLLOW = ['ACA-02', 'COM-02', 'COM-03', 'VB-04']              # TPL-AST lines still Default
OWN = ['ACA-01', 'COM-01', 'VB-01', 'VB-02', 'VB-03']           # customized one by one (Rubric_Custom)


def chung_levels(d: dict) -> list[dict]:
    return [{'level_code': lv['level_code'], 'enabled': lv['enabled'] == 'Y', 'range_from': lv['range_from'],
             'description': lv['description']} for lv in d['rubric_chung']['rubric']]


def _froms(rub: list[dict]) -> list:
    return [lv['range_from'] for lv in rub]


def _core(rub: list[dict]) -> list[tuple]:
    return [(lv['enabled'], lv['range_from'], lv['range_to'], lv['description']) for lv in rub]


def _put(client, h, code, levels, rev):
    return client.put(f'/api/templates/{code}/rubric', json={'revision': rev, 'levels': levels}, headers=h)


def _reset(client, h, code, part, rev):
    return client.post(f'/api/templates/{code}/rubric/reset', json={'revision': rev, 'part': part}, headers=h)


@pytest.mark.ts('TS-05.1')
@pytest.mark.br('BR-06.1', 'BR-09.1', 'BR-07.1')
@pytest.mark.req('DR-47', 'TR-rubric.save_rubric_edit>customized', 'TR-rubric.reset_both>default')
def test_ts05_rubric_chung_of_tpl_ast_moves_only_the_kpis_still_default(client):
    h = login(client, CHR)
    d = client.get('/api/templates/TPL-AST', headers=h).json()          # 01/01/2026: TPL-AST still Draft
    rc = d['rubric_chung']
    assert (rc['rubric_status'], _froms(rc['rubric']), rc['rubric'][0]['enabled']) == ('Customized', AST, 'N')
    assert rc['rubric_actions'] == ['edit', 'reset']
    for code in FOLLOW:                                                 # seed: the 4 lines follow the rubric chung
        assert kpi_of(d, code)['rubric_status'] == 'Default' and _core(kpi_of(d, code)['rubric']) == _core(rc['rubric'])
    assert {kpi_of(d, c)['rubric_status'] for c in OWN} == {'Customized'}
    own = {c: _core(kpi_of(d, c)['rubric']) for c in OWN}
    d = _reset(client, h, 'TPL-AST', 'both', d['revision']).json()     # back to Rating_Scale: the 4 follow
    assert (d['rubric_chung']['rubric_status'], _froms(d['rubric_chung']['rubric'])) == ('Default', SCALE)
    assert all(_froms(kpi_of(d, c)['rubric']) == SCALE and kpi_of(d, c)['rubric_status'] == 'Default' for c in FOLLOW)
    lv = chung_levels(d)                                                # TS-05.1: loosen the ranges, 1A off, save
    for x, v in zip(lv, AST, strict=True):
        x['range_from'] = v
    lv[0]['enabled'] = False
    r = _put(client, h, 'TPL-AST', lv, d['revision'])
    assert r.status_code == 200, r.text
    d = r.json()
    assert d['rubric_chung']['rubric_status'] == 'Customized'
    for code in FOLLOW:
        rub = kpi_of(d, code)['rubric']
        assert kpi_of(d, code)['rubric_status'] == 'Default' and _froms(rub) == AST
        assert (rub[0]['enabled'], rub[0]['merged_into'], rub[1]['eff_from'], rub[1]['eff_to'], rub[1]['absorbs']) == ('N', '1B', 110.0, None, ['1A'])
    for code in OWN:                                                    # customized lines keep theirs
        assert kpi_of(d, code)['rubric_status'] == 'Customized' and _core(kpi_of(d, code)['rubric']) == own[code]


@pytest.mark.br('BR-07.1')
@pytest.mark.req('TR-rubric.reset_partial>customized')
def test_kpi_reset_goes_back_to_the_rubric_chung_then_follows_it(client):
    h = login(client, CHR)
    d = client.get('/api/templates/TPL-AST', headers=h).json()
    aca = kpi_of(d, 'ACA-01')                                           # own description; range still Rating_Scale
    assert (aca['rubric'][0]['range_from'], aca['rubric'][0]['is_default_range']) == (130, 'N')   # ≠ rubric chung now
    own_desc = [lv['description'] for lv in aca['rubric']]
    d = client.post('/api/templates/TPL-AST/rubrics/ACA-01/reset', json={'revision': d['revision'], 'part': 'range'}, headers=h).json()
    r = kpi_of(d, 'ACA-01')
    assert (r['rubric_status'], _froms(r['rubric']), r['rubric'][0]['enabled']) == ('Customized', AST, 'N')
    assert [lv['description'] for lv in r['rubric']] == own_desc       # range only
    d = client.post('/api/templates/TPL-AST/rubrics/ACA-01/reset', json={'revision': d['revision'], 'part': 'both'}, headers=h).json()
    assert kpi_of(d, 'ACA-01')['rubric_status'] == 'Default' and _core(kpi_of(d, 'ACA-01')['rubric']) == _core(d['rubric_chung']['rubric'])
    lv = chung_levels(d)
    lv[2]['range_from'] = 104                                           # 2A from 104%: ACA-01 follows again
    rub = kpi_of(_put(client, h, 'TPL-AST', lv, d['revision']).json(), 'ACA-01')['rubric']
    assert (rub[2]['range_from'], rub[3]['range_to']) == (104, 104)


@pytest.mark.br('BR-05.1', 'BR-04.1')
@pytest.mark.req('TR-rubric.create_template>default')
def test_number_kpi_still_default_follows_rubric_chung_times_target(client):
    h = login(client, CHR)
    d = client.post('/api/templates', json=three_kpi_template(), headers=h).json()   # OPS-03: Number, target 4.2
    assert (d['rubric_chung']['rubric_status'], _froms(d['rubric_chung']['rubric'])) == ('Default', SCALE)
    assert d['rubric_chung']['rubric_actions'] == ['edit']
    lv = chung_levels(d)
    lv[1]['range_from'] = 120                                           # 1B from 120%
    d = _put(client, h, d['template_code'], lv, d['revision']).json()
    ops = kpi_of(d, 'OPS-03')['rubric']
    assert kpi_of(d, 'OPS-03')['rubric_status'] == 'Default'
    assert (ops[0]['range_from'], ops[1]['range_from'], ops[2]['range_to']) == (5.46, 5.04, 5.04)   # 120% × 4.2
    assert kpi_of(d, 'OPS-01')['rubric'][1]['range_from'] == 120


@pytest.mark.br('BR-04.1')
def test_kpi_added_later_takes_the_current_rubric_chung(client):
    h = login(client, CHR)
    d = client.get('/api/templates/TPL-AST', headers=h).json()
    form = form_of(d)
    kra_of(form, 'KRA-01')['kpis'].append({'kpi_code': 'ACA-05', 'weight_in_kra': 10})
    r = client.put('/api/templates/TPL-AST', json=form, headers=h)
    assert r.status_code == 200, r.text
    new = kpi_of(r.json(), 'ACA-05')
    assert (new['rubric_status'], _froms(new['rubric']), new['rubric'][0]['enabled']) == ('Default', AST, 'N')


@pytest.mark.br('BR-08.1', 'BR-06.1')
@pytest.mark.req('PM-08')
def test_rubric_chung_rules(client, db):
    h = login(client, CHR)
    d = client.get('/api/templates/TPL-TCH', headers=h).json()
    lv = chung_levels(d)
    lv[3]['range_from'] = 116                                           # 2B above 2A (105)
    r = _put(client, h, 'TPL-TCH', lv, d['revision'])
    assert r.status_code == 409 and r.json()['code'] == 'BR-08.1' and 'level.2B.range_from' in r.json()['fields']
    same = _put(client, h, 'TPL-TCH', chung_levels(d), d['revision'])
    assert same.status_code == 409 and same.json()['message'] == 'Không có thay đổi để lưu'
    assert _reset(client, h, 'TPL-TCH', 'both', d['revision']).json()['code'] == 'TR'          # Default: nothing to reset
    assert _put(client, h, 'TPL-TCH', lv, d['revision'] - 1).json()['code'] == 'DR-05'
    assert _put(client, login(client, CAHR_C01), 'TPL-TCH', lv, d['revision']).status_code == 403
    publish_2026(db)
    d = client.get('/api/templates/TPL-TCH', headers=h).json()
    assert d['rubric_chung']['rubric_actions'] == []
    lv = chung_levels(d)
    lv[2]['range_from'] = 104
    r = _put(client, h, 'TPL-TCH', lv, d['revision'])
    assert r.status_code == 409 and r.json()['code'] == 'BR-06.1'


@pytest.mark.br('BR-38.6')
def test_publish_again_lists_the_rubric_chung_change(client, db):
    publish_2026(db)
    h = login(client, CHR)
    d = client.get('/api/templates/TPL-TCH', headers=h).json()
    d = client.post('/api/templates/TPL-TCH/revoke', json={'revision': d['revision'], 'reason': 'Nới range 2A'}, headers=h).json()
    lv = chung_levels(d)
    lv[2]['range_from'] = 104
    d = _put(client, h, 'TPL-TCH', lv, d['revision']).json()
    assert (kpi_of(d, 'ACA-02')['rubric'][2]['range_from'], kpi_of(d, 'ACA-01')['rubric'][2]['range_from']) == (104, 105)
    assert client.post('/api/templates/TPL-TCH/publish', json={'revision': d['revision']}, headers=h).status_code == 200
    items = {c['item']: c['new'] for c in client.get('/api/templates/TPL-TCH/history', headers=h).json()[-1]['changes']}
    assert (items['Rubric chung'], items['Rubric ACA-02']) == ('range 2A', 'range 2A') and 'Rubric ACA-01' not in items
