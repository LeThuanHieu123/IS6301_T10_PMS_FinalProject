"""Kết quả Mid-Year, for reference only (decision 0032, CR-029; BR-47.4): the level of every KRA and of the whole goal sheet,
for each side and for both. Same formula and rounding as Year-End (BR-20.2, BR-21.1) through services/rating/score.py, with
the Mid-Year levels and the Self : L1 weights of the policy fixed into the cycle (POL-2026 30 : 70): a KPI self 3A (6 points)
and L1 4B (3 points) gives 0,3 × 6 + 0,7 × 3 = 3,9 → 4A. Only levels go out, never a score (BR-21.1, BR-36.5).
BR-33.2: nothing here is stored, nor added into the Year-End score or the final rating.

Who sees what follows core/visibility.py through view.py (BR-36.7, BR-47.3): a side the viewer may not see is null. A side
alone has a KRA level once every KPI of that KRA has its level, and a total once every KPI of the sheet has. The level of
both sides (KRA and total) only when the viewer sees both and both have a level on every KPI with a weight."""
from decimal import Decimal

from sqlalchemy.orm import Session

from app.data.config_tables import AppraisalCycle, AppraisalPolicy
from app.data.goal_tables import GoalLine, GoalSheet
from app.services.midyear.sides import L1, SELF, Side
from app.services.rating import score
from app.services.rating.level_names import name_vn


def weights(db: Session, gs: GoalSheet) -> tuple[Decimal, Decimal] | None:
    """Self : L1 of the policy fixed into the cycle (BR-33.1); None while the cycle has none."""
    c = db.get(AppraisalCycle, gs.cycle_id)
    p = db.get(AppraisalPolicy, c.policy_code) if c is not None and c.policy_code else None
    return (Decimal(p.self_weight), Decimal(p.l1_weight)) if p is not None else None


def _row(x: GoalLine, self_level: str, l1_level: str) -> dict:
    return {'kpi_code': x.kpi_code, 'kra_code': x.kra_code, 'kra_weight': x.kra_weight, 'weight_in_kra': x.weight_in_kra,
            'self': self_level, 'l1': l1_level}


def _one_side(lines: list[GoalLine], side: Side) -> tuple[dict[str, str], str | None]:
    """KRA levels and the total level of one side alone. The side's level goes in both places of score.compute, so its
    'self' sums are exactly the side's own sums (Sample_Calculation rows 29, 30), whatever the weights."""
    by_kra: dict[str, list[GoalLine]] = {}
    for x in lines:
        by_kra.setdefault(x.kra_code, []).append(x)
    full = [x for xs in by_kra.values() if all(getattr(y, side.level) for y in xs) for x in xs]
    if not full:
        return {}, None
    r = score.compute([_row(x, getattr(x, side.level), getattr(x, side.level)) for x in full], 100, 0)
    kras = {k['kra_code']: score.level_of(k['self']) for k in r['kras']}
    return kras, score.level_of(r['self_total']) if len(full) == len(lines) else None


def _both(lines: list[GoalLine], w: tuple[Decimal, Decimal] | None, s: Side, l1: Side) -> tuple[dict[str, str], str | None]:
    if w is None or not lines or not all(getattr(x, s.level) and getattr(x, l1.level) for x in lines):
        return {}, None
    r = score.compute([_row(x, getattr(x, s.level), getattr(x, l1.level)) for x in lines], *w)
    return {k['kra_code']: k['level'] for k in r['kras']}, r['level']


def view(db: Session, gs: GoalSheet, lines: list[GoalLine], see_self: bool, see_l1: bool,
         sides: tuple[Side, Side] = (SELF, L1)) -> dict:
    """The part `result` of the Mid-Year block: weights, one row per KRA (self, l1, level), the totals and the Vietnamese
    name of the level of both sides ("Đạt kỳ vọng"). Year-End passes its own two sides (services/yearend/result.py)."""
    lines = [x for x in lines if x.kra_weight > 0 and x.weight_in_kra > 0]          # no 0% line since v26 (DR-10, CHECK): safety net
    w = weights(db, gs)
    s_side, l_side = sides
    s_kras, s_total = _one_side(lines, s_side) if see_self else ({}, None)
    l_kras, l_total = _one_side(lines, l_side) if see_l1 else ({}, None)
    b_kras, b_total = _both(lines, w, s_side, l_side) if see_self and see_l1 else ({}, None)
    kras: list[dict] = []
    for x in lines:
        if not kras or kras[-1]['kra_code'] != x.kra_code:
            kras.append({'kra_code': x.kra_code, 'kra_name': x.kra_name, 'kra_weight': float(x.kra_weight),
                         'self': s_kras.get(x.kra_code), 'l1': l_kras.get(x.kra_code), 'level': b_kras.get(x.kra_code)})
    return {'self_weight': float(w[0]) if w else None, 'l1_weight': float(w[1]) if w else None, 'kras': kras,
            'self_level': s_total, 'l1_level': l_total, 'level': b_total, 'label': name_vn(b_total)}
