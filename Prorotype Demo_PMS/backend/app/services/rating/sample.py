"""Sample ratings for the demo data (decision 0009 C3, F3): the 2025 cycle and the 2026 scenarios need many people
rated. A fixed seed (random.Random(key)) gives the same numbers after every reset. Nothing here is a business rule:
the numbers go through the same progress / suggestion code (progress.py) and, for 2026, through the real services.

- level: drawn from a spread around 3A / 3B (most people meet expectations), never a level switched off;
- achievement: a number that falls inside that level's range of the goal line's own rubric (middle of the range; the
  exact value of an "exact" level such as 3A = 100%), turned back into the KPI's unit (Percentage ÷ base, Lower
  inverted, Number as is), one decimal; count units (giờ, hồ sơ, sáng kiến…) are whole numbers. The level then follows the
  rounded number, so a sample achievement always matches its suggested level."""
import random
from decimal import ROUND_HALF_UP, Decimal

from app.services.rating import progress
from app.services.template.rubric import LEVELS

SPREAD = (('1A', 2), ('1B', 5), ('2A', 10), ('2B', 17), ('3A', 26), ('3B', 20), ('4A', 10), ('4B', 6), ('5A', 3), ('5B', 1))
COUNT_UNITS = {'giờ', 'hồ sơ', 'sáng kiến', 'lỗi', 'sự kiện', 'học sinh'}
Q1 = Decimal('0.1')                 # numbers people type: one decimal (95.5 %, 4.3 điểm)


def rng(key: str) -> random.Random:
    return random.Random(key)


def draw_level(r: random.Random, on: list[str]) -> str:
    level = r.choices([lv for lv, _ in SPREAD], weights=[w for _, w in SPREAD])[0]
    i = LEVELS.index(level)
    return next(code for code in LEVELS[i:] + LEVELS[:i][::-1] if code in on)


def _bounds(rubric: list[dict], level: str) -> tuple[Decimal | None, Decimal | None, bool]:
    """(from, upper, exact) of a level among the levels still on: upper = from of the nearest level on above it."""
    rows = sorted(rubric, key=lambda x: LEVELS.index(x['level_code']))
    me = next(x for x in rows if x['level_code'] == level)
    f, t = progress.dec(me['range_from']), progress.dec(me['range_to'])
    if f is not None and t is not None and f == t:
        return f, f, True
    above = [x for x in rows[:LEVELS.index(level)] if x['enabled'] == 'Y'
             and not (x['range_from'] is not None and x['range_to'] is not None and progress.dec(x['range_from']) == progress.dec(x['range_to']))]
    upper = progress.dec(above[-1]['range_from']) if above else None
    return f, upper, False


def value_for(line, phase: str, level: str) -> Decimal:
    """An achievement whose progress lands in `level` (before any rounding of count units)."""
    get = (lambda k: line[k]) if isinstance(line, dict) else (lambda k: getattr(line, k))
    f, upper, exact = _bounds(get('rubric'), level)
    number = get('progress_type') == 'Number'
    step = progress.dec(get('target')) / 10 if number else Decimal(10)
    if exact:
        p = f
    elif f is None:
        p = upper - step
    elif upper is None:
        p = f if number else f + step / 2              # a 1A of a 5-point scale stays on the scale (4.8, not 5.01)
    else:
        p = (f + upper) / 2
    if number:
        return p.quantize(Q1, ROUND_HALF_UP)
    b = progress.base(get('target'), get('cumulative'), phase)
    a = b * 100 / p if get('direction') == 'Lower' else p * b / 100
    if get('unit') in COUNT_UNITS:
        return a.quantize(Decimal(1), ROUND_HALF_UP)
    return a.quantize(Q1, ROUND_HALF_UP)


def rate(line, phase: str, key: str) -> tuple[Decimal, str]:
    """(achievement, level = its suggestion) for one box, the same for the same key after every reset."""
    r = rng(key)
    get = (lambda k: line[k]) if isinstance(line, dict) else (lambda k: getattr(line, k))
    level = draw_level(r, progress.enabled_levels(get('rubric')))
    a = value_for(line, phase, level)
    return a, progress.evaluate(line, phase, a)['suggested']


def near(line, phase: str, key: str, base_level: str) -> tuple[Decimal, str]:
    """An L1 box next to the employee's: mostly the same level, sometimes one level up or down (fixed seed)."""
    r = rng(key)
    get = (lambda k: line[k]) if isinstance(line, dict) else (lambda k: getattr(line, k))
    on = progress.enabled_levels(get('rubric'))
    i = on.index(base_level) if base_level in on else 0
    step = r.choices((0, -1, 1), weights=(70, 15, 15))[0]
    level = on[min(max(i + step, 0), len(on) - 1)]
    a = value_for(line, phase, level)
    return a, progress.evaluate(line, phase, a)['suggested']
