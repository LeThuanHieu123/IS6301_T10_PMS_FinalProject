"""CR-029 vòng 3 (decision 0032 C1, F2; review G4.6 F3): the Mid-Year result with the real levels of the 2026 sample after
S-MYCLOSE2026, no database. Every KPI has its own weight in its KRA and every KRA its own weight, so the test sees the
weights at both tiers and that the total is added from the raw KRA scores, never from rounded ones (BR-21.1 through
services/rating/score.py; Self : L1 = POL-2026 30 : 70).

- GS-2026-022 Cao Minh Quân: total 6,222 → 3A "Đạt kỳ vọng"; KRA-09 self 3A (6,2), L1 2B (6,6) → 3A (6,48).
- GS-2026-019 Mai Thị Diễm: KRA-09 self 3B (4,6), L1 4A (4,2) → 4A (4,32), a level that is not the rounded level of
  either side alone; total 4,152 → 4A "Đạt một phần"."""
from decimal import Decimal

import pytest

from app.data.goal_tables import GoalLine
from app.services.midyear import result
from app.services.rating import score

KRAS = {'KRA-01': ('Giảng dạy', 30), 'KRA-02': ('Học viên', 35), 'KRA-03': ('Phụ huynh', 15), 'KRA-04': ('Phát triển', 10),
        'KRA-07': ('Vận hành', 80), 'KRA-09': ('Giá trị', 10)}
GS22 = [('KRA-01', 'ACA-01', 60, '3A', '3A'), ('KRA-01', 'ACA-02', 40, '3A', '2B'),     # (KRA, KPI, weight in KRA, self, L1)
        ('KRA-02', 'ACA-03', 60, '2B', '2B'), ('KRA-02', 'ACA-04', 40, '3A', '3A'),
        ('KRA-03', 'COM-01', 60, '2B', '2B'), ('KRA-03', 'COM-02', 40, '3A', '3A'),
        ('KRA-04', 'COM-03', 100, '3A', '4B'),
        ('KRA-09', 'VB-01', 40, '2B', '2A'), ('KRA-09', 'VB-02', 20, '3A', '3A'), ('KRA-09', 'VB-03', 20, '3A', '3A'),
        ('KRA-09', 'VB-04', 20, '3B', '3B')]
GS19 = [('KRA-07', 'OPS-01', 40, '4B', '4B'), ('KRA-07', 'OPS-02', 30, '4B', '4B'), ('KRA-07', 'OPS-03', 30, '3A', '3A'),
        ('KRA-04', 'COM-03', 100, '3A', '3A'),
        ('KRA-09', 'VB-01', 40, '3B', '4A'), ('KRA-09', 'VB-02', 20, '4B', '4B'), ('KRA-09', 'VB-03', 20, '3A', '3A'),
        ('KRA-09', 'VB-04', 20, '4A', '4A')]


def _rows(sheet: list[tuple]) -> list[dict]:
    return [{'kpi_code': p, 'kra_code': k, 'kra_weight': KRAS[k][1], 'weight_in_kra': w, 'self': s, 'l1': l1}
            for k, p, w, s, l1 in sheet]


def _lines(sheet: list[tuple]) -> list[GoalLine]:
    return [GoalLine(kra_code=k, kra_name=KRAS[k][0], kpi_code=p, kra_weight=Decimal(KRAS[k][1]), weight_in_kra=Decimal(w),
                     my_self_level=s, my_l1_level=l1) for k, p, w, s, l1 in sheet]


@pytest.fixture
def policy(monkeypatch):
    monkeypatch.setattr(result, 'weights', lambda db, gs: (Decimal(30), Decimal(70)))      # POL-2026 fixed into CYC-2026


@pytest.mark.br('BR-47.4')                                  # the formula is BR-20.2 / BR-21.1 (INC-7); BR-47.4 carries its example
def test_score_compute_with_the_real_levels_of_gs_2026_022_and_019():
    r = score.compute(_rows(GS22), 30, 70)
    kras = {k['kra_code']: k for k in r['kras']}
    assert [(kras[c]['score'], kras[c]['level']) for c in ('KRA-01', 'KRA-02', 'KRA-04', 'KRA-09')] == [
        (Decimal('6.28'), '3A'), (Decimal('6.6'), '2B'), (Decimal('3.9'), '4A'), (Decimal('6.48'), '3A')]
    assert (kras['KRA-09']['self'], kras['KRA-09']['l1']) == (Decimal('6.2'), Decimal('6.6'))
    assert (r['self_total'], r['l1_total']) == (Decimal('6.32'), Decimal('6.18'))
    assert (r['total'], r['level']) == (Decimal('6.222'), '3A')                    # raw KRA scores; rounded ones would give 6,3
    r = score.compute(_rows(GS19), 30, 70)
    k9 = next(k for k in r['kras'] if k['kra_code'] == 'KRA-09')
    assert (k9['self'], k9['l1'], k9['score'], k9['level']) == (Decimal('4.6'), Decimal('4.2'), Decimal('4.32'), '4A')
    assert (r['total'], r['level']) == (Decimal('4.152'), '4A')                    # rounded KRA levels would give 4,2


@pytest.mark.br('BR-47.4')
def test_result_view_shows_the_levels_of_each_side_and_of_both(policy):
    r = result.view(None, None, _lines(GS22), True, True)
    by = {k['kra_code']: (k['self'], k['l1'], k['level']) for k in r['kras']}
    assert by == {'KRA-01': ('3A', '3A', '3A'), 'KRA-02': ('2B', '2B', '2B'), 'KRA-03': ('2B', '2B', '2B'),
                  'KRA-04': ('3A', '4B', '4A'), 'KRA-09': ('3A', '2B', '3A')}
    assert (r['self_level'], r['l1_level'], r['level'], r['label']) == ('3A', '3A', '3A', 'Đạt kỳ vọng')
    assert (r['self_weight'], r['l1_weight']) == (30, 70)
    r = result.view(None, None, _lines(GS19), True, True)
    assert [(k['self'], k['l1'], k['level']) for k in r['kras'] if k['kra_code'] == 'KRA-09'] == [('3B', '4A', '4A')]
    assert (r['level'], r['label']) == ('4A', 'Đạt một phần')
    zero = GoalLine(kra_code='KRA-09', kra_name='Giá trị', kpi_code='VB-05', kra_weight=Decimal(10), weight_in_kra=Decimal(0))
    r = result.view(None, None, _lines(GS22) + [zero], True, True)                  # older data: a 0% line never waits (safety net)
    assert (r['level'], [k['level'] for k in r['kras'] if k['kra_code'] == 'KRA-09']) == ('3A', ['3A'])
