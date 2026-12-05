"""SP7 system task "Calculate Score pre Normalization" (BR-32.3, docx 4.10; statuses.yaml calculate_score_pre_normalization),
run right after the L1 submits: the levels of both sides of every KPI go through the engine (services/rating/score.py) with
the weights of the policy fixed into the cycle (BR-33.1; POL-2026 30 : 70). Stored on the goal line (ye_kpi_score) and the goal
sheet (ye_self_score, ye_l1_score, pre_norm_score, pre_norm_level), then YE Manager-Rated → Pre-Normalized. The score block of
the page (KRA scores too) is computed from the same levels and weights, so what is shown always equals what is stored."""
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core import state_machine
from app.core.context import SYSTEM
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.services.goal import build
from app.services.rating import score
from app.services.yearend import window


def weights(db: Session, gs: GoalSheet) -> tuple[Decimal, Decimal]:
    p = window.policy(db, db.get(AppraisalCycle, gs.cycle_id))
    if p is None:
        raise ValueError(f'{gs.cycle_code} chưa chốt Appraisal Policy: không tính được điểm Year-End')
    return Decimal(p.self_weight), Decimal(p.l1_weight)


def result(db: Session, gs: GoalSheet) -> dict:
    rows = [{'kpi_code': x.kpi_code, 'kra_code': x.kra_code, 'kra_weight': x.kra_weight, 'weight_in_kra': x.weight_in_kra,
             'self': x.ye_self_level, 'l1': x.ye_l1_level} for x in build.lines(db, gs)]
    return score.compute(rows, *weights(db, gs))


def calculate(db: Session, gs: GoalSheet) -> dict:
    r = result(db, gs)
    for x in build.lines(db, gs):
        x.ye_kpi_score = r['kpis'][x.kpi_code]['score']
    gs.ye_self_score, gs.ye_l1_score, gs.pre_norm_score, gs.pre_norm_level = r['self_total'], r['l1_total'], r['total'], r['level']
    state_machine.transition(db, 'Goal Sheet', gs, gs.goal_sheet_id, 'calculate_score_pre_normalization', SYSTEM, 'SYS')
    return r


def _n(v: Decimal) -> float:
    return float(v)


def view(db: Session, gs: GoalSheet) -> dict:
    """The score part of the block (core/visibility.py ye_score decides who gets it)."""
    r = result(db, gs)
    sw, lw = weights(db, gs)
    names = {x.kra_code: x.kra_name for x in build.lines(db, gs)}
    return {'self_weight': _n(sw), 'l1_weight': _n(lw), 'self_total': _n(r['self_total']), 'l1_total': _n(r['l1_total']),
            'total': _n(r['total']), 'level': r['level'],
            'self_level': score.level_of(r['self_total']), 'l1_level': score.level_of(r['l1_total']),
            'kpis': [{'kpi_code': k, 'score': _n(v['score']), 'level': v['level']} for k, v in r['kpis'].items()],
            'kras': [{'kra_code': k['kra_code'], 'kra_name': names[k['kra_code']], 'kra_weight': _n(k['kra_weight']),
                      'self': _n(k['self']), 'l1': _n(k['l1']), 'score': _n(k['score']), 'level': k['level']} for k in r['kras']]}
