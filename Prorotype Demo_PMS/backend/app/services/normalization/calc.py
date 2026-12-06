"""Normalization arithmetic (BR-22.1, BR-23.1, BR-23.2, BR-25.2, BR-26.1, BR-26.2, BR-27.1, DR-28; xlsx Normalization,
Calibration_Pool; brief INC-08 "INC-8" mục Khái niệm). Pure functions, Decimal, no database; the test oracle is
tests/test_inc8_norm_oracle.py (written before this file).

- guideline = [{level_code, standard_share, tolerance}] (fractions); ideal mean = Σ share × points of the level (5.5).
- pool mean: kept exact for the gap, shown with 6 digits; gap = ideal ÷ exact mean − 1, rounded to 6 digits.
- suggested level: gap to the nearest 5% step, a tie goes away from 0 (−7.5% → −10%, DR-28), clamped to ±15%; none when
  the pool has fewer people than the minimum of Settings (BR-25.2).
- post norm = MIN(10, MAX(1, pre × (1 + pct))) with 6 digits; final rating = the level of that score (score.level_of).
- the level of a person overrides the level of the pool (BR-23.2).
- a level is off the guideline when |exact share − standard share| > tolerance (equal is not off).
- people by the guideline: expected = standard share × people (exact), expected_people = that rounded half-up to a whole
  person, the only one the screen shows (CR-033, decision 0035 B4); the warning still compares the shares."""
from decimal import ROUND_HALF_UP, Decimal

from app.services.rating.score import POINTS, level_of, q6

STEP = Decimal('0.05')
CAP = Decimal('0.15')
ONE, TEN = Decimal(1), Decimal(10)
ORDER = list(POINTS)                     # 1A .. 5B


def ideal_mean(guideline: list[dict]) -> Decimal:
    return sum((Decimal(g['standard_share']) * POINTS[g['level_code']] for g in guideline), Decimal(0))


def pool_mean(scores: list[Decimal]) -> Decimal:
    return q6(sum(scores, Decimal(0)) / len(scores))


def gap(ideal: Decimal, scores: list[Decimal]) -> Decimal:
    exact = sum(scores, Decimal(0)) / Decimal(len(scores))
    return q6(Decimal(ideal) / exact - 1)


def round_step(g: Decimal) -> Decimal:
    step = (Decimal(g) / STEP).quantize(ONE, ROUND_HALF_UP) * STEP         # ROUND_HALF_UP = ties away from 0 (DR-28)
    return max(min(step, CAP), -CAP).quantize(Decimal('0.01')) + 0


def suggest(scores: list[Decimal], ideal: Decimal, min_size: int) -> Decimal | None:
    if not scores or len(scores) < min_size:              # BR-25.2
        return None
    return round_step(gap(ideal, scores))


def post_norm(pre: Decimal, pct: Decimal) -> Decimal:
    return q6(min(TEN, max(ONE, Decimal(pre) * (ONE + Decimal(pct)))))


def final_level(score: Decimal) -> str:
    return level_of(score)


def resolve(pool_pct: Decimal | None, own_pct: Decimal | None) -> Decimal | None:
    return own_pct if own_pct is not None else pool_pct


def distribution(levels: list[str], guideline: list[dict]) -> list[dict]:
    n = len(levels)
    by = {g['level_code']: g for g in guideline}
    out = []
    for code in ORDER:
        count = levels.count(code)
        exact = Decimal(count) / Decimal(n) if n else Decimal(0)
        std, tol = Decimal(by[code]['standard_share']), Decimal(by[code]['tolerance'])
        out.append({'level_code': code, 'points': POINTS[code], 'standard_share': std, 'tolerance': tol,
                    'expected': std * n, 'expected_people': int((std * n).quantize(ONE, ROUND_HALF_UP)),
                    'count': count, 'share': q6(exact), 'deviation': q6(exact - std), 'warn': n > 0 and abs(exact - std) > tol})
    return out


def level_code_of(pct: Decimal) -> str:
    whole = int((Decimal(pct) * 100).to_integral_value(ROUND_HALF_UP))
    return 'NL-000' if whole == 0 else f"NL-{'P' if whole > 0 else 'M'}{abs(whole):02d}"
