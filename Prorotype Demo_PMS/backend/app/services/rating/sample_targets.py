"""Sample levels that hit a given Year-End score (decision 0009 B1; CR-001 row 4): the 2026 demo data must give each person of
sheet Calibration_Pool exactly his score before normalization (EMP-075 = 8.10 → 2A …), going through the real self rating and
L1 rating. Nothing here is a business rule: it only picks levels; the score itself is always computed by score.py.

Search: start from every KPI at the whole points under the target (both sides), raise the heaviest KPIs one level while
the total stays under the target, then look for 1 to 4 level changes (a side, a
KPI, a step of −3 .. +3 among the levels still on) whose sum closes the gap exactly, meeting in the middle with tables of
single and pair changes. With the self side fixed (the employee already self-rated, or was locked at 5B) only L1 changes are
searched, and when no exact mix exists the closest one is kept (e.g. 5B self caps the score at 7.3)."""
from decimal import Decimal
from itertools import combinations

from app.services.rating import progress, score

STEPS = (-3, -2, -1, 1, 2, 3)
HUNDRED = Decimal(100)


def _line(x) -> dict:
    get = (lambda k: x[k]) if isinstance(x, dict) else (lambda k: getattr(x, k))
    return {'kpi_code': get('kpi_code'), 'kra_code': get('kra_code'), 'kra_weight': Decimal(get('kra_weight')),
            'weight_in_kra': Decimal(get('weight_in_kra')), 'on': [score.POINTS[c] for c in progress.enabled_levels(get('rubric'))]}


def _near(on: list[int], p: int) -> int:
    return min(on, key=lambda v: (abs(v - p), -v))


def _total(rows: list[dict], s: dict, l1: dict, sw: Decimal, lw: Decimal) -> Decimal:
    return score.compute([{**r, 'self': score.BY_POINTS[s[r['kpi_code']]], 'l1': score.BY_POINTS[l1[r['kpi_code']]]}
                          for r in rows], sw, lw)['total']


def plan(lines, self_weight, l1_weight, target, fixed_self: dict[str, str] | None = None) -> tuple[dict[str, str], dict[str, str]]:
    """({kpi: self level}, {kpi: L1 level}) whose total equals `target` (or comes closest)."""
    rows = [_line(x) for x in lines]
    sw, lw, t = Decimal(self_weight), Decimal(l1_weight), Decimal(str(target))
    base = max(int(t), 1)                          # every KPI at the whole points under the target, then fill up greedily
    s = {r['kpi_code']: score.POINTS[fixed_self[r['kpi_code']]] if fixed_self else _near(r['on'], base) for r in rows}
    l1 = {r['kpi_code']: _near(r['on'], base) for r in rows}
    gap = t - _total(rows, s, l1, sw, lw)
    for r in sorted(rows, key=lambda x: -x['kra_weight'] * x['weight_in_kra']):
        eff = r['kra_weight'] * r['weight_in_kra'] / HUNDRED / HUNDRED
        for side, now, w in (('l', l1, lw), ('s', s, sw)):
            up = now[r['kpi_code']] + 1
            if (side == 'l' or not fixed_self) and up in r['on'] and eff * w / HUNDRED <= gap:
                now[r['kpi_code']] = up
                gap -= eff * w / HUNDRED
    moves = []                                     # (gap closed, side, kpi, new points)
    for r in rows:
        eff = r['kra_weight'] * r['weight_in_kra'] / HUNDRED / HUNDRED
        for side, now, w in (('s', s, sw), ('l', l1, lw)):
            if side == 's' and fixed_self:
                continue
            for d in STEPS:
                p = now[r['kpi_code']] + d
                if p in r['on']:
                    moves.append((eff * w / HUNDRED * d, side, r['kpi_code'], p))
    pairs: dict[Decimal, tuple] = {}
    for a, b in combinations(moves, 2):
        if (a[1], a[2]) != (b[1], b[2]):
            pairs.setdefault(a[0] + b[0], (a, b))
    singles = {m[0]: (m,) for m in moves}
    found = singles.get(gap) or pairs.get(gap)
    if found is None:
        for m in moves:
            rest = pairs.get(gap - m[0])
            if rest and all((m[1], m[2]) != (x[1], x[2]) for x in rest):
                found = (m, *rest)
                break
    if found is None:
        for key, pr in pairs.items():
            rest = pairs.get(gap - key)
            if rest and len({(x[1], x[2]) for x in (*pr, *rest)}) == 4:
                found = (*pr, *rest)
                break
    if found is None and gap:                      # no exact mix: the closest single or pair change
        best = min([*singles.items(), *pairs.items()], key=lambda kv: abs(gap - kv[0]), default=None)
        found = best[1] if best and abs(gap - best[0]) < abs(gap) else ()
    for _, side, kpi, p in found or ():
        (s if side == 's' else l1)[kpi] = p
    return ({k: score.BY_POINTS[v] for k, v in s.items()}, {k: score.BY_POINTS[v] for k, v in l1.items()})
