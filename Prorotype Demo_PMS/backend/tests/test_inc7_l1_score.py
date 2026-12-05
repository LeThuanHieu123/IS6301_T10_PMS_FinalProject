"""INC-7b test oracle of the Year-End score before normalization (brief INC-07 "INC-7b" AC-b3, AC-b4; BR-20, BR-21, BR-33.1,
BR-34.2; TS-11.1, TS-12.1, TS-17.1). Golden numbers are read from the xlsx (sheet Sample_Calculation, spec/raw), never typed
by hand: weights, the level each side picked, the score of each KPI and KRA, the totals 8.08 / 7.62 / 7.758 (2A) and the
5B case 5.634 (3A). The engine takes the weights of the policy as a parameter (the yellow cell of the sheet), so TS-17.1
(self 0%) is checked here without touching the locked POL-2026."""
import json
from decimal import Decimal

import pytest

from app.core.config import settings
from app.services.rating import score

RAW = json.loads((settings.spec_dir / 'raw' / 'xlsx_Sample_Calculation.json').read_text(encoding='utf-8'))
BY_ROW = {r['row']: r['cells'] for r in RAW}
KPI_ROWS = range(8, 19)                 # ACA-01 .. VB-04
KRA_ROWS = range(22, 27)
D = Decimal


def _pct(v: str) -> Decimal:
    return D(v) * 100                   # the sheet keeps weights as fractions (0.3); goal lines keep percents (30)


def sample_lines(changes: dict[str, tuple[str | None, str | None]] | None = None) -> list[dict]:
    """The 11 KPI of Cao Minh Quân as the engine reads them; `changes` {kpi: (self level, L1 level)} replaces picks."""
    out = []
    for n in KPI_ROWS:
        c = BY_ROW[n]
        s, l1 = (changes or {}).get(c[2], (None, None))
        out.append({'kpi_code': c[2], 'kra_code': c[0], 'kra_weight': _pct(c[1]), 'weight_in_kra': _pct(c[5]),
                    'self': s or c[12], 'l1': l1 or c[14]})
    return out


def total_of(row: int) -> Decimal:
    return D(BY_ROW[row][2])


@pytest.mark.br('BR-20.1')
def test_points_of_each_level():
    assert [score.POINTS[x] for x in ('1A', '1B', '2A', '2B', '3A', '3B', '4A', '4B', '5A', '5B')] == list(range(10, 0, -1))
    for n in KPI_ROWS:                  # the sheet's own S and L columns
        c = BY_ROW[n]
        assert (score.POINTS[c[12]], score.POINTS[c[14]]) == (int(c[13]), int(c[15]))


@pytest.mark.br('BR-20.2', 'BR-33.1')
@pytest.mark.req('PM-30@INC-7')
def test_sample_calculation_kpi_kra_and_totals():
    r = score.compute(sample_lines(), D(30), D(70))
    for n in KPI_ROWS:
        c = BY_ROW[n]
        assert r['kpis'][c[2]]['score'] == D(c[16]), c[2]                     # 0.3 × S + 0.7 × L
    kras = {k['kra_code']: k for k in r['kras']}
    for n in KRA_ROWS:
        c = BY_ROW[n]
        k = kras[c[0]]
        assert (k['self'], k['l1'], k['score'], k['level']) == (D(c[3]), D(c[4]), D(c[5]), c[6]), c[0]
    assert (r['self_total'], r['l1_total'], r['total']) == (total_of(29), total_of(30), total_of(31))   # 8.08, 7.62, 7.758
    assert r['total'] == D('0.3') * r['self_total'] + D('0.7') * r['l1_total'] == total_of(32)
    assert r['level'] == BY_ROW[33][2] == '2A'


@pytest.mark.br('BR-21.1')
@pytest.mark.ts('TS-11.1')
def test_level_of_a_score_rounds_six_digits_then_half_up():
    assert [score.level_of(D(x)) for x in ('7.49', '7.5', '7.758', '5.634', '10', '1', '1.4999995', '1.4999994')] == \
        ['2B', '2A', '2A', '3A', '1A', '5B', '5A', '5B']        # 1.4999995 → 1.500000 → 2 (6 digits first, then half-up)


@pytest.mark.br('BR-21.1')
@pytest.mark.ts('TS-12.1')
def test_ts12_1_total_749_and_750_from_the_raw_numbers():
    """Changes of picks found on the sample: ACA-02 self 3A → 4A and ACA-04 L1 2A → 3A gives 7.49; COM-03 self 1B → 3A and
    ACA-02 L1 3A → 4A gives 7.50. The KRA scores shown are rounded, the total comes from the raw numbers."""
    low = score.compute(sample_lines({'ACA-02': ('4A', None), 'ACA-04': (None, '3A')}), D(30), D(70))
    high = score.compute(sample_lines({'COM-03': ('3A', None), 'ACA-02': (None, '4A')}), D(30), D(70))
    assert (low['total'], low['level']) == (D('7.49'), '2B')
    assert (high['total'], high['level']) == (D('7.50'), '2A')
    assert sum(k['score'] * k['kra_weight'] for k in low['kras']) / 100 == low['total']


@pytest.mark.ts('TS-17.1')
@pytest.mark.br('BR-20.2', 'BR-33.1')
def test_ts17_1_self_level_and_self_weight_change_the_total():
    down = score.compute(sample_lines({'ACA-01': ('2A', None)}), D(30), D(70))
    assert down['kpis']['ACA-01']['score'] == D('0.3') * 8 + D('0.7') * 8 == D('8.0')
    assert down['total'] == D('7.704')                                       # 7.758 − 0.3 × 0.18 × 1
    zero = score.compute(sample_lines(), D(0), D(100))
    assert zero['total'] == zero['l1_total'] == total_of(30) == D('7.62')


@pytest.mark.br('BR-34.2')
def test_missing_self_rating_counts_5b_on_every_kpi():
    five_b = score.compute(sample_lines({x['kpi_code']: ('5B', None) for x in sample_lines()}), D(30), D(70))
    assert five_b['self_total'] == 1
    assert (five_b['total'], five_b['level']) == (total_of(37), BY_ROW[38][2]) == (D('5.634'), '3A')


@pytest.mark.br('BR-20.2')
def test_scores_are_decimals_kept_to_six_digits():
    r = score.compute(sample_lines(), D(30), D(70))
    values = [r['total'], r['self_total'], r['l1_total'], *(k['score'] for k in r['kras']), *(k['score'] for k in r['kpis'].values())]
    assert all(isinstance(v, Decimal) and v == v.quantize(D('0.000001')) for v in values)


@pytest.mark.br('BR-21.1')
def test_total_adds_raw_kra_scores_not_the_rounded_ones_shown():
    """Review G4.7b F4: weights 33.33 / 66.67 make KRA-1 = 9.53331; shown with 4 digits it is 9.5333 (ADR-09). The total must come
    from the raw number: 8.044362, not 8.044359 from the rounded KRA."""
    lines = [{'kpi_code': 'K1', 'kra_code': 'R1', 'kra_weight': D('33.33'), 'weight_in_kra': D('33.33'), 'self': '1A', 'l1': '1A'},
             {'kpi_code': 'K2', 'kra_code': 'R1', 'kra_weight': D('33.33'), 'weight_in_kra': D('66.67'), 'self': '1A', 'l1': '1B'},
             {'kpi_code': 'K3', 'kra_code': 'R2', 'kra_weight': D('66.67'), 'weight_in_kra': D(100), 'self': '2A', 'l1': '2B'}]
    r = score.compute(lines, D(30), D(70))
    kra = {k['kra_code']: k['score'] for k in r['kras']}
    assert kra == {'R1': D('9.53331'), 'R2': D('7.3')}
    shown = sum(v.quantize(D('0.0001')) * w for v, w in ((kra['R1'], D('33.33')), (kra['R2'], D('66.67')))) / 100
    assert shown.quantize(D('0.000001')) == D('8.044359')
    assert r['total'] == D('8.044362') != shown.quantize(D('0.000001'))
