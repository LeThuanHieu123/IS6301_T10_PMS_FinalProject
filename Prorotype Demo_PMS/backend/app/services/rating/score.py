"""Year-End score before normalization (BR-20, BR-21, BR-33.1; docx 6.5; xlsx Sample_Calculation; brief INC-07 "INC-7b").
The one place that turns levels into scores; pure functions, no database.

- Points of a level (BR-20.1): 1A = 10, 1B = 9, … 5B = 1.
- KPI score = self% × S + L1% × L, the weights of the policy fixed into the cycle (POL-2026 30 : 70); a missing self
  rating is 5B on every KPI, so S = 1 (BR-34.2).
- KRA score = Σ(KPI score × weight of the KPI in its KRA) ÷ 100; total = Σ(KRA score × KRA weight) ÷ 100. The self total and
  the L1 total add up the same way (Sample_Calculation rows 29, 30).
- Decimal all the way; every score kept to 6 digits half-up (CLAUDE.md, ADR-09). The total is added from the raw KRA scores,
  never from rounded ones (BR-21.1). A level is the score rounded to 6 digits, then half-up to a whole number of points
  (7.49 → 7 → 2B; 7.50 → 8 → 2A), at every tier (KPI, KRA, total)."""
from decimal import ROUND_HALF_UP, Decimal

from app.services.template.rubric import LEVELS

POINTS = {code: 10 - i for i, code in enumerate(LEVELS)}        # LEVELS = 1A .. 5B
BY_POINTS = {v: k for k, v in POINTS.items()}
Q6 = Decimal('0.000001')
HUNDRED = Decimal(100)


def q6(v: Decimal) -> Decimal:
    return v.quantize(Q6, ROUND_HALF_UP)


def level_of(value: Decimal) -> str:
    whole = int(q6(Decimal(value)).quantize(Decimal(1), ROUND_HALF_UP))
    return BY_POINTS[min(max(whole, 1), 10)]


def kpi_score(self_level: str, l1_level: str, self_weight: Decimal, l1_weight: Decimal) -> Decimal:
    return (self_weight * POINTS[self_level] + l1_weight * POINTS[l1_level]) / HUNDRED


def compute(lines: list[dict], self_weight, l1_weight) -> dict:
    """`lines`: {kpi_code, kra_code, kra_weight, weight_in_kra (percents), self, l1 (levels)} in KRA order. Answer:
    kpis {code: {self, l1, score, level}}, kras [{kra_code, kra_weight, self, l1, score, level}], self_total, l1_total,
    total, level; every score a Decimal of 6 digits."""
    sw, lw = Decimal(self_weight), Decimal(l1_weight)
    kpis, kras = {}, {}
    for x in lines:
        s, l1 = POINTS[x['self']], POINTS[x['l1']]
        raw = kpi_score(x['self'], x['l1'], sw, lw)
        kpis[x['kpi_code']] = {'self': s, 'l1': l1, 'score': q6(raw), 'level': level_of(raw)}
        w = Decimal(x['weight_in_kra']) / HUNDRED
        k = kras.setdefault(x['kra_code'], {'kra_code': x['kra_code'], 'kra_weight': Decimal(x['kra_weight']),
                                            'self': Decimal(0), 'l1': Decimal(0), 'score': Decimal(0)})
        k['self'] += s * w
        k['l1'] += l1 * w
        k['score'] += raw * w
    totals = {'self': Decimal(0), 'l1': Decimal(0), 'score': Decimal(0)}
    for k in kras.values():
        for part in totals:
            totals[part] += k[part] * k['kra_weight'] / HUNDRED
    out_kras = [{**k, 'self': q6(k['self']), 'l1': q6(k['l1']), 'score': q6(k['score']), 'level': level_of(k['score'])}
                for k in kras.values()]
    return {'kpis': kpis, 'kras': out_kras, 'self_total': q6(totals['self']), 'l1_total': q6(totals['l1']),
            'total': q6(totals['score']), 'level': level_of(totals['score'])}
