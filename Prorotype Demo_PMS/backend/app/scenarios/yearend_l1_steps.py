"""Steps of the INC-7b data, each one a real service call as the right person (design 04 §6; brief INC-07 "INC-7b" Dữ liệu):
the levels each side picks so that a person of sheet Calibration_Pool gets exactly his score before normalization (decision
0009 B1, services/rating/sample_targets.py), the self rating and the L1 rating with those levels, and the Demo tools button
"Sinh đánh giá Year-End cho người còn lại" (CR-001 row 4). People not in the sheet get sample levels (fixed seed, key YE-2026).
A number is the sample number of its level (services/rating/sample.py); when rounding moves its suggestion elsewhere the side
writes a short nhận xét, as DR-18 asks. Every Submit carries the five nhận xét tổng kết of its side (BR-47.5, `fill_summary`)."""
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import clock, stamps
from app.core.context import Actor
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.data.seed import summary_text
from app.data.seed.loader import rows as sheet_rows
from app.scenarios.inc4_campus import actor_of
from app.services.goal import build
from app.services.midyear import rater, summary
from app.services.rating import progress, sample, sample_targets
from app.services.yearend import l1_rating, rating, scoring, sides, window

YEAR_KEY = 'YE-2026'
NOTE = 'Chọn theo minh chứng cả năm của KPI này.'


def targets() -> dict[str, Decimal]:
    """Score before normalization of each person of sheet Calibration_Pool (column 'Điểm Year-End số lẻ')."""
    return {c[0]: Decimal(c[6]) for c in sheet_rows('Calibration_Pool', r'EMP-\d{3}') if c[6]}


def plan(db: Session, gs: GoalSheet, fixed_self: dict[str, str] | None = None) -> tuple[dict[str, str], dict[str, str]]:
    """({kpi: self level}, {kpi: L1 level}) for one goal sheet of 2026."""
    lines = build.lines(db, gs)
    goal = targets().get(gs.emp_code)
    if goal is not None:
        return sample_targets.plan(lines, *scoring.weights(db, gs), goal, fixed_self)
    s = fixed_self or {x.kpi_code: sample.rate(x, 'YE', f'{YEAR_KEY}-{gs.emp_code}-{x.kpi_code}')[1] for x in lines}
    return s, {x.kpi_code: sample.near(x, 'YE', f'{YEAR_KEY}-L1-{gs.emp_code}-{x.kpi_code}', s[x.kpi_code])[1] for x in lines}


def row(line, level: str, box) -> dict:
    """The line of one side: the number in its box when it already suggests `level`, else the sample number of the level."""
    a = box if box is not None and progress.evaluate(line, 'YE', box)['suggested'] == level else sample.value_for(line, 'YE', level)
    hint = progress.evaluate(line, 'YE', a)['suggested']
    return {'kpi_code': line.kpi_code, 'achievement': a, 'level': level, 'note': None if hint == level else NOTE}


def self_rows(db: Session, gs: GoalSheet, typed: dict[str, Decimal] | None = None) -> list[dict]:
    levels, _ = plan(db, gs)
    out = []
    for x in build.lines(db, gs):
        if typed and x.kpi_code in typed:
            a = typed[x.kpi_code]
            out.append({'kpi_code': x.kpi_code, 'achievement': a, 'level': progress.evaluate(x, 'YE', a)['suggested']})
        else:
            out.append(row(x, levels[x.kpi_code], x.ye_self_achievement))
    return out


def fill_summary(db: Session, me: Actor, gs: GoalSheet, side: str, given: dict[str, str] | None = None) -> None:
    """The five nhận xét tổng kết of one side at Year-End ('Employee' / 'L1'): `given`, the sample text for the rest."""
    summary.save(db, me, gs, sides.BY_NAME[side], gs.revision, summary_text.boxes(gs.emp_code, side, given, 'YE'))


def rate_self(db: Session, gs: GoalSheet) -> None:
    me = actor_of(db, gs.emp_code)
    with stamps.acting(db, me):
        fill_summary(db, me, gs, 'Employee')
        rating.submit(db, me, gs, gs.revision, self_rows(db, gs))


def l1_rows(db: Session, gs: GoalSheet, picks: dict[str, tuple[str, str | None]] | None = None) -> list[dict]:
    """The L1 lines: the plan for the self levels already there (or `picks` {kpi: (level, note)})."""
    lines = build.lines(db, gs)
    fixed = {x.kpi_code: x.ye_self_level for x in lines}
    planned, levels = plan(db, gs)
    if planned != fixed:
        _, levels = plan(db, gs, fixed)
    out = []
    for x in lines:
        r = row(x, levels[x.kpi_code], x.ye_l1_achievement)
        if picks and x.kpi_code in picks:
            r['level'], r['note'] = picks[x.kpi_code]
        out.append(r)
    return out


def rate_l1(db: Session, gs: GoalSheet, save_only: bool = False) -> bool:
    """The person rating now submits (or only saves) the L1 rating; False when nobody rates this goal sheet."""
    who, _ = rater.rater_of(db, gs)
    if who is None:
        return False
    me = actor_of(db, who)
    with stamps.acting(db, me):
        if not save_only:                                  # a draft (EMP-021) keeps its Tổng kết empty, as half done
            fill_summary(db, me, gs, 'L1')
        (l1_rating.save if save_only else l1_rating.submit)(db, me, gs, gs.revision, l1_rows(db, gs))
    return True


def generate(db: Session, cycle_code: str = 'CYC-2026') -> dict[str, int]:
    """Demo tools: every goal sheet of the cycle still open gets its self rating (while the self window is open) and its L1
    rating (when somebody may rate it now), through the services and the rights of each person (CR-001 row 4)."""
    done = {'self': 0, 'l1': 0, 'skipped': 0}
    q = select(GoalSheet).where(GoalSheet.cycle_code == cycle_code, GoalSheet.status.in_(('MY Completed', *window.L1_WAITING)))
    for gs in db.scalars(q.order_by(GoalSheet.goal_sheet_id)).all():
        c = db.get(AppraisalCycle, gs.cycle_id)
        if gs.status == 'MY Completed':
            if window.self_block(c, gs, clock.today(db)):
                done['skipped'] += 1
                continue
            rate_self(db, gs)
            done['self'] += 1
        if window.l1_block(c, gs, clock.today(db), window.l1_last(db, c)) is None and rate_l1(db, gs):
            done['l1'] += 1
        else:
            done['skipped'] += 1
    db.flush()
    return done
