"""INC-8 test oracle, pure calculations of normalization (brief INC-08 "INC-8" mục Khái niệm, AC-n1 .. AC-n4; BR-22.1,
BR-23.1, BR-25.2, BR-26.1, BR-26.2, BR-27.1, DR-28; TS-13.1, TS-14.1, TS-18.2). Written BEFORE the code (plan mục 9: INC-8 has
a reviewer turn before code), so the module is xfail(strict) until phase 2 builds `app.services.normalization.calc`; phase 2
removes the mark (strict: a test that starts passing while still marked fails the run, so the mark cannot be forgotten).

Golden numbers are read from the xlsx (spec/raw), never typed by hand: the level catalog and the guideline of sheet
Normalization (rows 5 - 11, 16 - 25; ideal mean 5.5 = row 26), the impact table (rows 31 - 40: 10 scores × 7 levels), sheet
Calibration_Pool (43 people: score after, normalized rating; pool table: people, pool mean, gap, suggested level; the
distribution of the 43 people before / after). Only the rounding edge cases (DR-28) and the TS-18.2 variant are typed.

Contract of `calc` (pure, Decimal, no database; brief INC-08 mục Khái niệm):
- guideline = [{level_code, standard_share, tolerance}] (fractions: 0.23, 0.05); ideal_mean(guideline) = Σ share × points.
- pool_mean(scores) = mean rounded to 6 digits (display); gap(ideal, scores) = ideal ÷ exact mean − 1, rounded to 6 digits.
- round_step(gap): nearest 5% step, a tie goes away from 0 (−7.5% → −10%), then clamp to ±15%.
- suggest(scores, ideal, min_size) = round_step(gap(...)), or None when the pool has fewer than min_size people (or none).
- post_norm(pre, pct) = MIN(10, MAX(1, pre × (1 + pct))) rounded to 6 digits; final_level(post) = the level of the score
  (6 digits, then half-up to whole points, as services/rating/score.level_of).
- resolve(pool_pct, own_pct): the level of the person overrides the level of the pool (BR-23.2); None when neither is set.
- distribution(levels, guideline) = 10 rows 1A .. 5B {level_code, standard_share, tolerance, count, share (6 digits),
  expected (standard_share × people), warn}; warn = |exact share − standard_share| > tolerance (equal is not a warning).
- level_code_of(pct): −0.15 → NL-M15 … 0 → NL-000 … 0.15 → NL-P15."""
import json
from decimal import ROUND_HALF_UP, Decimal

import pytest

from app.core.config import settings

pytestmark = pytest.mark.xfail(reason='INC-8 pha 2 chưa code services/normalization/calc.py', strict=True)

D = Decimal
Q6 = D('0.000001')
RAW = settings.spec_dir / 'raw'
NORM = {r['row']: r['cells'] for r in json.loads((RAW / 'xlsx_Normalization.json').read_text(encoding='utf-8'))}
POOL = {r['row']: r['cells'] for r in json.loads((RAW / 'xlsx_Calibration_Pool.json').read_text(encoding='utf-8'))}
PEOPLE_ROWS = [n for n in range(5, 48) if POOL.get(n, [''])[0].startswith('EMP-')]
POOL_ROWS = range(5, 10)            # C01 .. C05: pool, people, mean, ideal, gap, suggested, Recommended, Normalized for
DIST_ROWS = range(14, 24)           # 1A .. 5B: level, standard, actual n, actual %, post n, post %, warning after


def calc():
    from app.services.normalization import calc as c
    return c


def guideline() -> list[dict]:
    return [{'level_code': NORM[n][0], 'standard_share': D(NORM[n][2]), 'tolerance': D(NORM[n][3])} for n in range(16, 26)]


def scores_of(pool: str, swap: dict[str, Decimal] | None = None) -> list[Decimal]:
    rows = [POOL[n] for n in PEOPLE_ROWS if POOL[n][5] == pool]
    return [(swap or {}).get(c[0], D(c[6])) for c in rows]


# ---- catalog and guideline (xlsx Normalization) -------------------------------------------------------------------

@pytest.mark.br('BR-23.1')
def test_level_catalog_minus15_to_plus15_step_5():
    for n in range(5, 12):
        code, _name, pct, factor = NORM[n]
        assert calc().level_code_of(D(pct)) == code
        assert D(1) + D(pct) == D(factor)
    assert [D(NORM[n][2]) for n in range(5, 12)] == [D('-0.15'), D('-0.1'), D('-0.05'), D(0), D('0.05'), D('0.1'), D('0.15')]


@pytest.mark.br('BR-26.1', 'BR-27.1')
def test_ideal_mean_of_the_guideline_is_5_50():
    assert sum(g['standard_share'] for g in guideline()) == D(1)
    assert calc().ideal_mean(guideline()) == D(NORM[26][4]) == D('5.5')


# ---- suggested level of the pool (BR-26.1, BR-26.2, BR-25.2, DR-28) -----------------------------------------------

@pytest.mark.br('BR-26.1', 'BR-25.1')
@pytest.mark.ts('TS-13.1')
@pytest.mark.req('PM-30')
def test_pool_table_of_calibration_pool_c01_to_c05():
    """C01 128.458 ÷ 19 = 6.760947; 5.5 ÷ 6.760947 − 1 = −18.6505% → −15% (sheet rows 5 - 9)."""
    c, ideal = calc(), D('5.5')
    for n in POOL_ROWS:
        row = POOL[n]
        pool, people, mean, gap, suggested = row[14], int(row[15]), D(row[16]), D(row[18]), D(row[19])
        s = scores_of(pool)
        assert len(s) == people, pool
        assert c.pool_mean(s) == mean, pool
        assert c.gap(ideal, s) == gap, pool                   # the exact mean, not the rounded one (C01 −0.186505)
        assert c.suggest(s, ideal, 5) == suggested, pool       # −0.15, 0, −0.05, 0.15 (0.279 clamped), 0.05


@pytest.mark.br('BR-26.1')
@pytest.mark.req('DR-28')
@pytest.mark.parametrize('gap, step', [
    ('-0.075', '-0.10'), ('0.075', '0.10'), ('-0.025', '-0.05'), ('0.025', '0.05'), ('0.024999', '0'), ('-0.074999', '-0.05'),
    ('-0.186505', '-0.15'), ('0.279070', '0.15'), ('-0.175', '-0.15'), ('0.125', '0.15'), ('-0.017857', '0'), ('0', '0')])
def test_round_step_half_away_from_zero_then_clamp(gap, step):
    assert calc().round_step(D(gap)) == D(step)


@pytest.mark.br('BR-25.2')
def test_pool_below_minimum_people_has_no_suggestion():
    c, ideal, s = calc(), D('5.5'), scores_of('C04')       # 6 people, mean 4.3
    assert c.suggest(s, ideal, 5) == D('0.15')
    assert c.suggest(s[:5], ideal, 5) is not None
    assert c.suggest(s[:4], ideal, 5) is None
    assert c.suggest(s, ideal, 7) is None                  # the minimum comes from Settings (default 5)
    assert c.suggest([], ideal, 5) is None


@pytest.mark.br('BR-26.2', 'BR-34.2')
@pytest.mark.ts('TS-18.2')
def test_self_missing_5b_score_counts_in_pool_mean():
    """TS-18.2: EMP-022 at 5B on the self side scores 5.634 (INC-7b); it still counts in the mean of C01."""
    c, ideal = calc(), D('5.5')
    s = scores_of('C01', {'EMP-022': D('5.634')})
    assert len(s) == 19
    assert c.pool_mean(s) == D('6.649158')                 # (128.458 − 7.758 + 5.634) ÷ 19
    assert c.gap(ideal, s) == D('-0.172828')
    assert c.suggest(s, ideal, 5) == D('-0.15')


# ---- score after normalization and final rating (BR-22.1, BR-23.1, BR-23.2) ---------------------------------------

@pytest.mark.br('BR-22.1')
def test_impact_table_10_scores_x_7_levels():
    """Sheet Normalization rows 31 - 40: '8.16 → 2A' = post score shown with 2 digits → final rating; 10 is the ceiling."""
    c = calc()
    pcts = [D(NORM[n][2]) for n in range(5, 12)]
    for n in range(31, 41):
        row = NORM[n]
        pre = D(row[0])
        assert c.final_level(pre) == row[1]
        for pct, cell in zip(pcts, row[2:9], strict=True):
            shown, level = cell.split(' → ')
            post = c.post_norm(pre, pct)
            assert post.quantize(D('0.01'), ROUND_HALF_UP) == D(shown), (pre, pct)
            assert c.final_level(post) == level, (pre, pct)


@pytest.mark.br('BR-22.1', 'BR-28.1')
@pytest.mark.ts('TS-13.1')
def test_calibration_pool_score_after_and_normalized_rating_of_43_people():
    """EMP-022: 7.758 × 0.85 = 6.5943 → 2B; EMP-026: 10 × 0.85 = 8.5 → 1B; EMP-058: 1.3 × 1.15 = 1.495 → 5B."""
    c = calc()
    for n in PEOPLE_ROWS:
        row = POOL[n]
        pre, pct = D(row[6]), D(row[9])
        assert c.final_level(pre) == row[7], row[0]
        post = c.post_norm(pre, pct)
        assert post == D(row[10]).quantize(Q6), row[0]
        assert c.final_level(post) == row[11], row[0]
    assert c.post_norm(D('7.758'), D('-0.15')) == D('6.594300')
    assert c.final_level(D('6.5943')) == '2B'


@pytest.mark.br('BR-22.1')
def test_post_norm_stays_between_1_and_10():
    c = calc()
    assert c.post_norm(D('9.6'), D('0.15')) == D('10.000000')
    assert c.post_norm(D('1'), D('-0.15')) == D('1.000000')
    assert c.post_norm(D('1.1'), D('-0.15')) == D('1.000000')   # 0.935 → 1 (MAX 1)
    assert c.final_level(D('1.000000')) == '5B'


@pytest.mark.br('BR-23.1')
@pytest.mark.ts('TS-14.1', 'TS-15.1')
def test_redo_is_computed_from_the_score_before_normalization():
    """TS-14.1: round 1 −5%, round 2 −10% → 7.758 × 0.90 (not × 0.95 × 0.90); TS-15.1: No Change keeps the score."""
    c = calc()
    first = c.post_norm(D('7.758'), D('-0.05'))
    assert first == D('7.370100') and c.final_level(first) == '2B'
    second = c.post_norm(D('7.758'), D('-0.10'))
    assert second == D('6.982200') and c.final_level(second) == '2B'
    assert second != c.post_norm(first, D('-0.10'))
    assert c.post_norm(D('7.758'), D(0)) == D('7.758000') and c.final_level(D('7.758')) == '2A'


@pytest.mark.br('BR-23.2')
@pytest.mark.ts('TS-14.1')
def test_level_of_the_person_overrides_the_pool():
    c = calc()
    assert c.resolve(D('-0.10'), None) == D('-0.10')
    assert c.resolve(D('-0.10'), D(0)) == D(0)             # EMP-022 back to 0% by her own record
    assert c.resolve(None, D('0.05')) == D('0.05')
    assert c.resolve(None, None) is None


# ---- guideline distribution, warning (BR-27.1) --------------------------------------------------------------------

@pytest.mark.br('BR-27.1')
@pytest.mark.ts('TS-13.1')
def test_distribution_of_43_people_before_and_after():
    """Sheet Calibration_Pool rows 14 - 23: counts and shares match; after normalization no level is off the guideline
    ('OK'); before it 2B (30.2% vs 12% ± 5%), 3A (11.6% vs 23%) and 4A (7.0% vs 12%) are off; 1B (0% vs 5% ± 5%) is
    exactly on the edge, so no warning."""
    c, g = calc(), guideline()
    before = [POOL[n][7] for n in PEOPLE_ROWS]
    after = [POOL[n][11] for n in PEOPLE_ROWS]
    rows_before, rows_after = c.distribution(before, g), c.distribution(after, g)
    assert [r['level_code'] for r in rows_before] == [POOL[n][14] for n in DIST_ROWS]
    for r_b, r_a, n in zip(rows_before, rows_after, DIST_ROWS, strict=True):
        cell = POOL[n]
        assert r_b['standard_share'] == D(cell[15])
        assert (r_b['count'], r_b['share']) == (int(cell[16]), D(cell[17]))
        assert (r_a['count'], r_a['share']) == (int(cell[18]), D(cell[19]))
        assert r_a['warn'] is (cell[20] != 'OK')
        assert r_b['expected'] == D(cell[15]) * 43
    assert {r['level_code'] for r in rows_before if r['warn']} == {'2B', '3A', '4A'}


@pytest.mark.br('BR-27.1')
@pytest.mark.ts('TS-13.1')
def test_six_people_pool_one_person_is_16_7_percent():
    """TS-13.1: pools C02 - C05 have 6 people, so one person = 16.7% and a pool always keeps some level off the guideline."""
    c = calc()
    rows = c.distribution(['3A', '3B', '3B', '2B', '4A', '1A'], guideline())
    by = {r['level_code']: r for r in rows}
    assert by['1A']['share'] == D('0.166667') and by['1A']['warn'] is True
    assert by['3B']['share'] == D('0.333333') and by['3B']['warn'] is True        # 23% ± 5%
    assert by['5B']['count'] == 0 and by['5B']['warn'] is False                    # 0% vs 2% ± 5%
    assert any(r['warn'] for r in rows)
