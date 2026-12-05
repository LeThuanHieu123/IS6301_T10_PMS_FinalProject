"""CR-029 (decision 0032): Kết quả Mid-Year has a level per KRA and a total level, for reference only (BR-47.4; BR-33.2).
Same formula and rounding as Year-End (BR-20.2, BR-21.1; services/rating/score.py of PR #3) with the Self : L1 weights of
the policy fixed into the cycle (POL-2026 30 : 70); only levels go out. Each side follows BR-36.7 / BR-47.3; the level of
both sides only when the viewer sees both and both are complete."""
from decimal import Decimal

import pytest
from inc6_helpers import CAHR_C01, CHR_004, EMP_022, L1_020, block, fill_summary, kpis, login, open_mid_year, put_side, rows_from, submit_goals

from app.services.rating import score
from app.services.rating.level_names import name_vn

GS = 'GS-2026-022'
NOTE = 'Nhận xét mẫu cho mức đã chọn.'


def _all(b: dict, level: str) -> dict:
    return {code: (level, NOTE) for code in kpis(b)}


def _save(client, h, side: str, level: str, submit: bool = False) -> dict:
    if submit:
        fill_summary(client, h, GS, side)
    b = block(client, h, GS)
    r = put_side(client, h, GS, side, rows_from(client, h, b, side, picks=_all(b, level)), b['revision'], submit=submit)
    assert r.status_code == 200, r.text
    return r.json()['result']


def _sides(r: dict) -> tuple:
    return r['self_level'], r['l1_level'], r['level'], r['label']


@pytest.mark.br('BR-47.4')                                  # the formula is BR-20.2 / BR-21.1 (INC-7); BR-47.4 carries its example
def test_formula_of_decision_0032_c1():
    """3A (6 points) and 4B (3 points) at 30 : 70: 0,3 × 6 + 0,7 × 3 = 3,9 → 4A; a score is rounded to 6 digits, then
    half-up to whole points: 7,49 → 2B, 7,50 → 2A."""
    line = {'kpi_code': 'K1', 'kra_code': 'R1', 'kra_weight': 100, 'weight_in_kra': 100, 'self': '3A', 'l1': '4B'}
    r = score.compute([line], 30, 70)
    assert r['total'] == Decimal('3.900000') and r['level'] == '4A'
    assert (score.level_of(Decimal('7.49')), score.level_of(Decimal('7.50'))) == ('2B', '2A')
    assert score.level_of(Decimal('7.4999995')) == '2A'                             # 6 digits first: 7,500000 → 2A
    assert (name_vn('4A'), name_vn('3A'), name_vn('1B')) == ('Đạt một phần', 'Đạt kỳ vọng', 'Vượt trội')


@pytest.mark.ts('TS-42.2')
@pytest.mark.br('BR-47.4', 'BR-36.7', 'BR-47.3', 'BR-33.2')
def test_each_viewer_sees_the_levels_of_the_sides_shown(client, db):
    open_mid_year(db)
    submit_goals(db, 'EMP-022')
    me, l1, hr, chr_ = login(client, EMP_022), login(client, L1_020), login(client, CAHR_C01), login(client, CHR_004)
    r = _save(client, me, 'Employee', '3A')                                         # draft: the employee sees his own levels
    assert _sides(r) == ('3A', None, None, None) and {k['self'] for k in r['kras']} == {'3A'}
    for h in (l1, hr):                                                              # nobody else before his Submit
        assert _sides(block(client, h, GS)['result']) == (None, None, None, None)
    _save(client, me, 'Employee', '3A', submit=True)
    assert _sides(block(client, hr, GS)['result']) == ('3A', None, None, None)
    r = _save(client, l1, 'L1', '4B')                                               # the L1 sees both: result while drafting
    assert _sides(r) == ('3A', '4B', '4A', 'Đạt một phần')
    assert {(k['self'], k['l1'], k['level']) for k in r['kras']} == {('3A', '4B', '4A')}
    assert (r['self_weight'], r['l1_weight']) == (30, 70)                           # POL-2026 fixed into CYC-2026
    for h in (me, hr):                                                              # L1 box hidden until the L1 Submit
        got = block(client, h, GS)['result']
        assert _sides(got) == ('3A', None, None, None) and all(k['l1'] is None and k['level'] is None for k in got['kras'])
    _save(client, l1, 'L1', '4B', submit=True)
    revision = block(client, chr_, GS)['revision']
    for h in (me, hr, chr_):
        assert _sides(block(client, h, GS)['result']) == ('3A', '4B', '4A', 'Đạt một phần')
    b = block(client, chr_, GS)
    assert b['revision'] == revision                                                # reading the result stores nothing (BR-33.2)
    assert all(set(k) == {'kra_code', 'kra_name', 'kra_weight', 'self', 'l1', 'level'} for k in b['result']['kras'])


@pytest.mark.br('BR-47.4')
def test_a_kra_level_waits_for_every_kpi_of_the_kra(client, db):
    open_mid_year(db)
    submit_goals(db, 'EMP-022')
    me = login(client, EMP_022)
    b = block(client, me, GS)
    first = b['kras'][0]
    rows = rows_from(client, me, b, 'Employee', picks=_all(b, '2A'))
    left = [x for x in rows if x['kpi_code'] != first['kpis'][0]['kpi_code']]       # one KPI of the first KRA without a level
    left.append({'kpi_code': first['kpis'][0]['kpi_code'], 'achievement': None, 'level': None, 'note': None})
    r = put_side(client, me, GS, 'Employee', left, b['revision']).json()['result']
    by = {k['kra_code']: k['self'] for k in r['kras']}
    assert by[first['kra_code']] is None and all(v == '2A' for c, v in by.items() if c != first['kra_code'])
    assert r['self_level'] is None                                                  # no total while a KPI has no level
