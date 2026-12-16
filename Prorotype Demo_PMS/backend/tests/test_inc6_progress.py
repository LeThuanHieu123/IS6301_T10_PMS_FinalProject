"""INC-6 progress and suggested level of a box (services/rating/progress.py; brief INC-06 "Progress và mức gợi ý"):
BR-17.5 (Mid-Year milestone = 50% target for a cumulative KPI), BR-17.6 (label and full-year number), the range rule
of the rubric (from included, to not, 3A exact, a level off hands its range down) and Sample_Calculation numbers."""
from decimal import Decimal

import pytest
from inc6_helpers import lines, sheet

from app.services.rating import progress


def _line(db, emp: str, kpi: str, year: int = 2025):
    return lines(db, sheet(db, emp, year))[kpi]


@pytest.mark.br('BR-17.5', 'BR-17.6')
def test_cumulative_kpi_is_compared_with_the_mid_year_milestone(db):
    com03 = _line(db, 'EMP-022', 'COM-03')                     # cumulative = Y, target 30 giờ
    ev = progress.evaluate(com03, 'MY', Decimal(15))
    assert (ev['progress'], ev['suggested']) == (100.0, '3A')
    assert ev['milestone'] == {'reached': True, 'year_pct': 50.0, 'base': 15.0}       # 'Cả năm: 15 / 30 giờ (50%)'
    low = progress.evaluate(com03, 'MY', Decimal(12))
    assert (low['progress'], low['suggested'], low['milestone']['reached']) == (80.0, '4B', False)
    year_end = progress.evaluate(com03, 'YE', Decimal(36))         # Year-End: full-year target (TS-36.3 of INC-7)
    assert (year_end['progress'], year_end['suggested'], year_end['milestone']) == (120.0, '1B', None)
    aca01 = progress.evaluate(_line(db, 'EMP-022', 'ACA-01'), 'MY', Decimal(80))      # not cumulative: full-year target
    assert (aca01['progress'], aca01['suggested'], aca01['milestone']) == (100.0, '3A', None)


def test_sample_calculation_numbers_and_the_range_rule(db):
    com02 = _line(db, 'EMP-022', 'COM-02')
    assert progress.evaluate(com02, 'YE', Decimal(90))['progress'] == 94.736842      # 90 ÷ 95, 6 digits half-up
    assert progress.evaluate(com02, 'YE', Decimal(90))['suggested'] == '4A'
    aca01 = _line(db, 'EMP-022', 'ACA-01')
    assert progress.evaluate(aca01, 'MY', Decimal(86))['suggested'] == '2A'           # 107.5%
    assert progress.evaluate(aca01, 'MY', Decimal('80.4'))['suggested'] == '2B'       # 100.5%: above the exact 3A
    assert progress.evaluate(aca01, 'MY', Decimal('79.6'))['suggested'] == '3B'       # 99.5%
    assert progress.evaluate(aca01, 'MY', Decimal(56))['suggested'] == '5A'           # 70% is in 5A (from included)
    assert progress.evaluate(aca01, 'MY', Decimal('55.9'))['suggested'] == '5B'
    com01 = _line(db, 'EMP-022', 'COM-01')                     # Number: progress = the number, ranges in points
    assert progress.evaluate(com01, 'MY', Decimal('4.5')) == {'progress': 4.5, 'suggested': '2A', 'milestone': None,
                                                               'fill': 107.14}
    assert progress.evaluate(com01, 'MY', None)['suggested'] is None


def test_a_level_switched_off_hands_its_range_to_the_level_below():
    rubric = [{'level_code': c, 'enabled': 'N' if c in ('1A', '3A') else 'Y', 'range_from': f, 'range_to': t}
              for c, f, t in (('1A', '130', None), ('1B', '115', '130'), ('2A', '105', '115'), ('2B', '100', '105'),
                              ('3A', '100', '100'), ('3B', '95', '100'), ('4A', '85', '95'), ('4B', '75', '85'),
                              ('5A', '70', '75'), ('5B', None, '70'))]
    line = {'progress_type': 'Percentage', 'direction': 'Higher', 'target': '100', 'cumulative': 'N', 'rubric': rubric}
    assert progress.evaluate(line, 'MY', Decimal(140))['suggested'] == '1B'     # 1A off (BR-09.1)
    assert progress.evaluate(line, 'MY', Decimal(100))['suggested'] == '3B'     # exactly 100 with 3A off → next level on below
    assert progress.enabled_levels(rubric) == ['1B', '2A', '2B', '3B', '4A', '4B', '5A', '5B']


def test_lower_is_better_and_zero(db):
    line = {'progress_type': 'Percentage', 'direction': 'Lower', 'target': '1500', 'cumulative': 'Y',
            'rubric': _line(db, 'EMP-022', 'ACA-01').rubric}
    ev = progress.evaluate(line, 'MY', Decimal(700))                         # FIN-01 example of decision 0009 M3
    assert (ev['progress'], ev['suggested'], ev['milestone']['reached']) == (107.142857, '2A', True)
    zero = progress.evaluate(line, 'MY', Decimal(0))
    assert (zero['progress'], zero['suggested'], zero['fill']) == (None, '1A', 200.0)   # DR-35 + CR-035: full overflow up to 200


def test_fill_clamp_allows_up_to_200_and_keeps_real_progress(db):
    aca01 = _line(db, 'EMP-022', 'ACA-01')                                   # Higher, target 80
    ev180 = progress.evaluate(aca01, 'MY', Decimal(144))                     # 180%: inside 0..200 clamp
    assert (ev180['progress'], ev180['fill']) == (180.0, 180.0)
    ev250 = progress.evaluate(aca01, 'MY', Decimal(200))                     # 250%: real progress kept, bar fill clamped at 200
    assert (ev250['progress'], ev250['fill']) == (250.0, 200.0)
