"""INC-3 rubric of a KPI line of the bản gốc: default of KPI Number (BR-05.1), edit one KPI (BR-06.1), Reset To Default by
part (BR-07.1, TS-04.1), range rule (BR-08.1), Enable Rating off (BR-09.1), Draft / Revoked only (PM-08). Rubric chung of
the template (CR-011, TS-05.1): test_inc3_rubric_chung.py."""
import pytest
from conftest import login
from inc3_helpers import CAHR_C01, CHR, kpi_of, levels_of, publish_2026, three_kpi_template


def _edit(client, h, code, kpi, levels, rev):
    return client.put(f'/api/templates/{code}/rubrics/{kpi}', json={'revision': rev, 'levels': levels}, headers=h)


def _reset(client, h, code, kpi, part, rev):
    return client.post(f'/api/templates/{code}/rubrics/{kpi}/reset', json={'revision': rev, 'part': part}, headers=h)


@pytest.mark.br('BR-05.1')
def test_default_range_of_a_number_kpi_is_percent_times_target(client):
    form = three_kpi_template()
    form['kras'][1]['kpis'] = [{'kpi_code': 'COM-01', 'weight_in_kra': 100}]
    form['kras'][1]['kra_code'] = 'KRA-03'
    d = client.post('/api/templates', json=form, headers=login(client, CHR)).json()
    com01 = kpi_of(d, 'COM-01')['rubric']                               # target 4.2 điểm / 5
    assert [(lv['level_code'], lv['range_from']) for lv in com01[:5]] == [('1A', 5.46), ('1B', 4.83), ('2A', 4.41), ('2B', 4.2), ('3A', 4.2)]
    assert (com01[9]['range_from'], com01[9]['range_to']) == (None, 2.94)


@pytest.mark.ts('TS-04.1')
@pytest.mark.br('BR-06.1', 'BR-07.1')
@pytest.mark.req('TR-rubric.save_rubric_edit>customized', 'TR-rubric.reset_partial>customized', 'TR-rubric.reset_both>default', 'PM-08')
def test_ts04_aca01_edit_description_then_reset_range_then_reset_both(client):
    h = login(client, CHR)
    d = client.get('/api/templates/TPL-TCH', headers=h).json()          # 01/01/2026: TPL-TCH still Draft
    assert kpi_of(d, 'ACA-01')['rubric_status'] == 'Customized'         # description by the teaching standard (Rubric_Custom)
    default_desc = [lv['description'] for lv in kpi_of(d, 'ACA-02')['rubric']]   # ACA-02 still Default
    lv = levels_of(d, 'ACA-01')
    lv[2]['description'] = 'Giáo án đạt chuẩn, được tổ chuyên môn chọn làm mẫu cho cả khối'
    d = _edit(client, h, 'TPL-TCH', 'ACA-01', lv, d['revision']).json()
    r = kpi_of(d, 'ACA-01')
    assert r['rubric_status'] == 'Customized' and r['rubric'][2]['description'].startswith('Giáo án đạt chuẩn')
    d = _reset(client, h, 'TPL-TCH', 'ACA-01', 'range', d['revision']).json()
    r = kpi_of(d, 'ACA-01')
    assert r['rubric_status'] == 'Customized' and r['rubric'][2]['description'].startswith('Giáo án đạt chuẩn')  # kept
    d = _reset(client, h, 'TPL-TCH', 'ACA-01', 'both', d['revision']).json()
    r = kpi_of(d, 'ACA-01')
    assert r['rubric_status'] == 'Default' and [lv['description'] for lv in r['rubric']] == default_desc
    assert _reset(client, h, 'TPL-TCH', 'ACA-01', 'both', d['revision']).json()['code'] == 'TR'   # nothing left to reset
    lv = levels_of(d, 'ACA-02')                                          # second example: a Default rubric, range too
    lv[2]['description'] = 'Nộp đúng hạn 105% - 115% số giáo án (đã tính cả bài kiểm tra)'
    lv[0]['range_from'] = 125                                           # 1A from 125, so 1B to 125
    d = _edit(client, h, 'TPL-TCH', 'ACA-02', lv, d['revision']).json()
    r = kpi_of(d, 'ACA-02')
    assert r['rubric_status'] == 'Customized' and r['rubric'][1]['range_to'] == 125.0
    d = _reset(client, h, 'TPL-TCH', 'ACA-02', 'range', d['revision']).json()
    r = kpi_of(d, 'ACA-02')
    assert r['rubric_status'] == 'Customized' and r['rubric'][0]['range_from'] == 130.0
    assert r['rubric'][2]['description'].startswith('Nộp đúng hạn 105%')        # reset range keeps the edited description
    d = _reset(client, h, 'TPL-TCH', 'ACA-02', 'description', d['revision']).json()
    assert kpi_of(d, 'ACA-02')['rubric_status'] == 'Default'            # the range part was default already


@pytest.mark.br('BR-08.1')
def test_range_rule_is_checked_when_saving(client):
    h = login(client, CHR)
    d = client.get('/api/templates/TPL-TCH', headers=h).json()
    lv = levels_of(d, 'ACA-04')
    lv[3]['range_from'] = 116                                           # 2B above 2A (115)
    r = _edit(client, h, 'TPL-TCH', 'ACA-04', lv, d['revision'])
    assert r.status_code == 409 and r.json()['code'] == 'BR-08.1' and 'level.2B.range_from' in r.json()['fields']
    lv = levels_of(d, 'ACA-04')
    lv[5]['range_from'] = 100                                           # 2B, 3A, 3B all from 100: two exact levels
    assert 'level.3B.range_from' in _edit(client, h, 'TPL-TCH', 'ACA-04', lv, d['revision']).json()['fields']
    lv = levels_of(d, 'ACA-04')
    lv[9]['enabled'], lv[1]['range_from'], lv[6]['description'] = False, None, ' '
    f = _edit(client, h, 'TPL-TCH', 'ACA-04', lv, d['revision']).json()['fields']
    assert {'level.5B.enabled', 'level.1B.range_from', 'level.4A.description'} <= set(f)
    same = _edit(client, h, 'TPL-TCH', 'ACA-04', levels_of(d, 'ACA-04'), d['revision'])
    assert same.status_code == 409 and same.json()['message'] == 'Không có thay đổi để lưu'


def test_exact_level_off_goes_to_the_level_below(client):
    h = login(client, CHR)
    d = client.get('/api/templates/TPL-TCH', headers=h).json()
    lv = levels_of(d, 'ACA-04')
    lv[4]['enabled'] = False                                            # 3A (exactly 100%) off: 100% becomes 3B
    rub = kpi_of(_edit(client, h, 'TPL-TCH', 'ACA-04', lv, d['revision']).json(), 'ACA-04')['rubric']
    assert (rub[4]['merged_into'], rub[5]['eff_from'], rub[5]['eff_to'], rub[5]['eff_to_inclusive']) == ('3B', 95.0, 100.0, True)
    assert rub[3]['eff_from_exclusive'] is True                         # 2B starts above 100% (3A is the exact level)


def test_rubric_edit_only_on_draft_or_revoked(client, db):
    publish_2026(db)
    h = login(client, CHR)
    d = client.get('/api/templates/TPL-TCH', headers=h).json()
    assert 'edit_rubric' not in d['allowed_actions'] and 'Revoke' in d['blocked']['edit_rubric']
    assert kpi_of(d, 'ACA-01')['rubric_actions'] == []
    r = _edit(client, h, 'TPL-TCH', 'ACA-01', levels_of(d, 'ACA-01'), d['revision'])
    assert r.status_code == 409 and r.json()['code'] == 'BR-06.1'
    assert _edit(client, login(client, CAHR_C01), 'TPL-TCH', 'ACA-01', levels_of(d, 'ACA-01'), d['revision']).status_code == 403
