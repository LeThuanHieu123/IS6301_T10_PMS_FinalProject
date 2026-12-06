"""CR-030 (decision 0033 B0, C3; decision 0032 B3, C6): the Year-End block sends the same level result as Mid-Year (`result`):
the level of every KRA and of the goal sheet for each side and for both, from services/rating/score.py with the Year-End
levels and the weights of the policy (POL-2026 30 : 70). Before publish the L1 and HR see the level before normalization
(= pre_norm_level, BR-21.1) and the employee sees no L1 side nor the level of both (BR-36.1, BR-36.7); after publish everyone
sees the final rating after normalization (BR-36.5). Only levels, never a score."""
import pytest
from inc8_helpers import CAHR_C01, CHR_004, EMP_022, L1_020, apply_pool, late, login, ok, publish, sheet, year_end

from app.services.goal import build
from app.services.rating import score
from app.services.rating.level_names import name_vn
from app.services.yearend import scoring


def _expected(db) -> dict:
    """KRA levels and totals of GS-2026-022 straight from the engine (Sample_Calculation: 7.758 → 2A)."""
    gs = sheet(db, 'EMP-022')
    r = scoring.result(db, gs)
    lines = build.lines(db, gs)
    one = {s: score.compute([{'kpi_code': x.kpi_code, 'kra_code': x.kra_code, 'kra_weight': x.kra_weight,
                              'weight_in_kra': x.weight_in_kra, 'self': getattr(x, f'ye_{s}_level'),
                              'l1': getattr(x, f'ye_{s}_level')} for x in lines], 100, 0) for s in ('self', 'l1')}
    return {'level': r['level'], 'pre_norm': gs.pre_norm_level,
            'kras': {k['kra_code']: k['level'] for k in r['kras']},
            'self_kras': {k['kra_code']: score.level_of(k['self']) for k in one['self']['kras']},
            'l1_kras': {k['kra_code']: score.level_of(k['self']) for k in one['l1']['kras']},
            'self_level': score.level_of(r['self_total']), 'l1_level': score.level_of(r['l1_total'])}


@pytest.mark.br('BR-21.1', 'BR-36.7@INC-7')
@pytest.mark.req('TS-11.1')
def test_before_publish_l1_and_hr_see_the_level_before_normalization(client, db):
    late(db)                                                    # 16/12/2026: EMP-020 submitted GS-2026-022 (7.758 → 2A)
    e = _expected(db)
    assert e['level'] == e['pre_norm'] == '2A'
    for who in (L1_020, CAHR_C01, CHR_004):
        r = year_end(client, login(client, who))['result']
        assert (r['self_weight'], r['l1_weight']) == (30, 70)
        assert (r['level'], r['label']) == ('2A', name_vn('2A'))
        assert (r['self_level'], r['l1_level']) == (e['self_level'], e['l1_level'])
        assert {k['kra_code']: k['level'] for k in r['kras']} == e['kras']
        assert {k['kra_code']: k['self'] for k in r['kras']} == e['self_kras']
        assert {k['kra_code']: k['l1'] for k in r['kras']} == e['l1_kras']
        assert not any('score' in key for key in r)             # levels only (BR-21.1)


@pytest.mark.br('BR-36.1', 'BR-36.7@INC-7')
def test_before_publish_the_employee_sees_only_his_own_side(client, db):
    late(db)
    e = _expected(db)
    r = year_end(client, login(client, EMP_022))['result']
    assert r['self_level'] == e['self_level'] and r['l1_level'] is None
    assert r['level'] is None and r['label'] is None
    assert all(k['l1'] is None and k['level'] is None for k in r['kras'])
    assert {k['kra_code']: k['self'] for k in r['kras']} == e['self_kras']


# BR-36.5 belongs to INC-8 (test_inc8_visibility.py); here only the Year-End result block after publish
def test_after_publish_everyone_sees_the_final_rating(client, db):
    late(db)
    h = login(client, CHR_004)
    ok(apply_pool(client, h, 'C01', 'NL-M15'))                 # 7.758 × 0,85 = 6.594 → 2B
    ok(publish(client, h, 'C01'))
    gs = sheet(db, 'EMP-022')
    db.refresh(gs)
    assert gs.final_level != gs.pre_norm_level                  # the final rating moved away from 2A at normalization
    for who in (EMP_022, L1_020, CAHR_C01):
        r = year_end(client, login(client, who))['result']
        assert (r['level'], r['label']) == (gs.final_level, name_vn(gs.final_level))
        assert r['l1_level'] is not None and all(k['level'] for k in r['kras'])
