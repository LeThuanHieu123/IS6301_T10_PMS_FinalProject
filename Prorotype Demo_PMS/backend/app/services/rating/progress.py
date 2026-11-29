"""Progress and suggested level of one achievement box (BR-17.1, BR-17.2, BR-17.5, BR-17.6; DR-35). Shared by Mid-Year
(INC-6) and Year-End (INC-7); computed when shown, never stored (physical_overrides computed_fields).

- Percentage: achievement ÷ base × 100; direction Lower: base ÷ achievement × 100 (achievement 0 → the highest level
  still on, DR-35). Number: progress = the achievement itself (the rubric ranges are numbers).
- base = full-year target; a cumulative KPI at Mid-Year is compared with the mid-year milestone = 50% target (BR-17.5).
  COM-03 of Cao Minh Quân: 15 giờ ÷ (30 × 50%) = 100% → 3A, 'Đạt mốc giữa năm' (BR-17.6).
- Decimal, 6 digits half-up (CLAUDE.md). Sample_Calculation COM-02: 90 ÷ 95 = 94.736842% → 4A.
- Level (BR-08.1, BR-09.1): from is included, to is not; a level whose from = to is "exactly" that value and wins
  (3A = 100%); a level switched off hands its range to the next level on below it (5B is always on)."""
from decimal import ROUND_HALF_UP, Decimal

from app.services.template.rubric import LEVELS

Q6 = Decimal('0.000001')
Q2 = Decimal('0.01')
HUNDRED = Decimal(100)


def dec(v) -> Decimal | None:
    return None if v is None or v == '' else Decimal(str(v))


def base(target, cumulative: str, phase: str) -> Decimal:
    t = dec(target)
    return t / 2 if phase == 'MY' and cumulative == 'Y' else t


def progress(progress_type: str, direction: str, target, cumulative: str, phase: str, achievement) -> Decimal | None:
    """None when there is no achievement, or achievement 0 on a Lower KPI (no ratio; DR-35 handles the level)."""
    a = dec(achievement)
    if a is None:
        return None
    if progress_type == 'Number':
        return a
    b = base(target, cumulative, phase)
    if direction == 'Lower':
        return None if a == 0 else (b / a * HUNDRED).quantize(Q6, ROUND_HALF_UP)
    return (a / b * HUNDRED).quantize(Q6, ROUND_HALF_UP)


def enabled_levels(rubric: list[dict]) -> list[str]:
    return [lv['level_code'] for lv in sorted(rubric, key=lambda x: LEVELS.index(x['level_code'])) if lv['enabled'] == 'Y']


def level_for(rubric: list[dict], value: Decimal) -> str:
    rows = sorted(rubric, key=lambda x: LEVELS.index(x['level_code']))
    hit = None
    for lv in rows:                                               # an "exact" level wins (3A = 100%)
        f, t = dec(lv['range_from']), dec(lv['range_to'])
        if f is not None and t is not None and f == t and value == f:
            hit = lv['level_code']
    if hit is None:
        for lv in rows:
            f, t = dec(lv['range_from']), dec(lv['range_to'])
            if f is not None and t is not None and f == t:
                continue
            if f is None or value >= f:
                hit = lv['level_code']
                break
    on = enabled_levels(rubric)
    i = LEVELS.index(hit)
    return next(code for code in LEVELS[i:] if code in on)     # off → next level on below (BR-09.1)


def suggest(rubric: list[dict], direction: str, achievement, value: Decimal | None) -> str | None:
    a = dec(achievement)
    if a is None:
        return None
    if value is None:                                            # Lower and achievement 0 (DR-35)
        return enabled_levels(rubric)[0]
    return level_for(rubric, value)


def evaluate(line, phase: str, achievement) -> dict:
    """{progress, suggested, milestone, bar} of one box of a goal line (GoalLine or a dict with the same keys)."""
    get = (lambda k: line[k]) if isinstance(line, dict) else (lambda k: getattr(line, k))
    p = progress(get('progress_type'), get('direction'), get('target'), get('cumulative'), phase, achievement)
    lvl = suggest(get('rubric'), get('direction'), achievement, p)
    a, t = dec(achievement), dec(get('target'))
    milestone = None
    if phase == 'MY' and get('cumulative') == 'Y' and a is not None:
        milestone = {'reached': p is None or p >= HUNDRED, 'year_pct': float((a / t * HUNDRED).quantize(Q2, ROUND_HALF_UP)),
                     'base': float(base(t, 'Y', 'MY'))}
    if a is None:
        fill = None
    elif get('progress_type') == 'Number':
        fill = (a / t * HUNDRED).quantize(Q2, ROUND_HALF_UP) if t else None
    else:
        fill = HUNDRED * 2 if p is None else p
    return {'progress': None if p is None else float(p), 'suggested': lvl, 'milestone': milestone,
            'fill': None if fill is None else float(min(max(fill, Decimal(0)), Decimal(150)))}
