"""INC-7b scenarios (start from reset-demo; real service calls with the right actor; brief INC-07 "INC-7b" Dữ liệu):

S-YE2026L1    05/11/2026, continues S-YE2026: 20/10 EMP-023 self-rates; 30/10 EMP-022 self-rates with the numbers and levels of
              sheet Sample_Calculation (COM-03 = 36 giờ, COM-02 = 95%); 01/11 EMP-027 and EMP-074 are locked at 5B; 02/11 the
              L1 EMP-020 saves a draft for EMP-021; nobody submitted an L1 rating yet (left for TS-10.2, TS-28.1, TS-34.2).
S-YELATE2026  16/12/2026, continues S-YE2026L1: 16/11 - 27/11 every L1 submits (EMP-022 with the L1 levels of Sample_Calculation:
              7.758 → 2A; the others the plan of their Calibration_Pool score), except the C04 Coordinator EMP-056; on 10/12 she
              submits EMP-057 and EMP-058; EMP-059 waits until the latest date 15/12 → YE Manager-Missing on 16/12 (TS-32.1)."""
import datetime as dt
import json
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import jobs, stamps
from app.data.goal_tables import GoalSheet
from app.data.seed.loader import RAW
from app.scenarios import yearend_l1_steps as steps
from app.scenarios.inc4_campus import actor_of
from app.scenarios.inc7a_yearend import ye_2026
from app.scenarios.midyear_steps import sheet
from app.scenarios.registry import Scenario, register
from app.services.goal import build
from app.services.rating import progress
from app.services.yearend import l1_rating, rating

C04_LATE = ('EMP-057', 'EMP-058', 'EMP-059')


def sample_022() -> dict[str, dict]:
    """Sheet Sample_Calculation, rows ACA-01 .. VB-04: {kpi: {self_ach, self, l1_ach, l1, note}} of Cao Minh Quân."""
    data = json.loads((RAW / 'xlsx_Sample_Calculation.json').read_text(encoding='utf-8'))
    out = {}
    for r in data:
        c = r['cells'] + [''] * 30
        if 8 <= r['row'] <= 18:
            out[c[2]] = {'self_ach': Decimal(c[19]), 'self': c[12], 'l1_ach': Decimal(c[8]), 'l1': c[14], 'note': c[18] or None}
    return out


NOTE_022 = 'Mức theo minh chứng cả năm.'


def _lines(db: Session, gs: GoalSheet, side: str) -> list[dict]:
    s, out = sample_022(), []
    for x in build.lines(db, gs):
        v = s[x.kpi_code]
        a, level = (v['self_ach'], v['self']) if side == 'self' else (v['l1_ach'], v['l1'])
        hint = progress.evaluate(x, 'YE', a)['suggested']
        note = None if hint == level else (v['note'] if side == 'l1' and v['note'] else NOTE_022)
        out.append({'kpi_code': x.kpi_code, 'achievement': a, 'level': level, 'note': note})
    return out


def rate_022(db: Session, side: str) -> None:
    gs = sheet(db, 'EMP-022')
    who = gs.emp_code if side == 'self' else 'EMP-020'
    me = actor_of(db, who)
    with stamps.acting(db, me):
        steps.fill_summary(db, me, gs, 'Employee' if side == 'self' else 'L1')        # BR-47.5
        (rating if side == 'self' else l1_rating).submit(db, me, gs, gs.revision, _lines(db, gs, side))


def _go(db: Session, d: dt.date) -> None:
    jobs.advance_to(db, d)


def ye_l1_2026(db: Session) -> None:
    ye_2026(db)
    _go(db, dt.date(2026, 10, 20))
    steps.rate_self(db, sheet(db, 'EMP-023'))
    _go(db, dt.date(2026, 10, 30))
    rate_022(db, 'self')
    _go(db, dt.date(2026, 11, 2))
    steps.rate_l1(db, sheet(db, 'EMP-021'), save_only=True)


def ye_late_2026(db: Session) -> None:
    ye_l1_2026(db)
    todo = [gs for gs in db.scalars(select(GoalSheet).where(GoalSheet.cycle_code == 'CYC-2026',
                                                            GoalSheet.status.in_(('YE Self-Rated', 'YE Self-Missing')))
                                    .order_by(GoalSheet.emp_code)) if gs.emp_code not in C04_LATE]
    plan: dict[dt.date, list[GoalSheet]] = {}
    for i, gs in enumerate(todo):
        plan.setdefault(dt.date(2026, 11, 16) + dt.timedelta(days=i % 12), []).append(gs)
    for day in sorted(plan):
        _go(db, day)
        for gs in plan[day]:
            if gs.emp_code == 'EMP-022':
                rate_022(db, 'l1')
            else:
                steps.rate_l1(db, gs)
    _go(db, dt.date(2026, 12, 10))
    for e in C04_LATE[:2]:
        steps.rate_l1(db, sheet(db, e))


register(Scenario('S-YE2026L1', 'L1 đánh giá Year-End ngày 05/11/2026: mọi nhân viên đã tự đánh giá hoặc bị 5B; EMP-020 đánh giá dở '
                  'EMP-021, chưa ai Submit (TS-10.2, TS-28.1, TS-34.2); sau S-YE2026', dt.date(2026, 11, 5), ye_l1_2026, 'INC-7'))
register(Scenario('S-YELATE2026', 'TS-32.1 ngày 16/12/2026: gần hết đã có điểm trước chuẩn hóa; C04 EMP-056 Submit EMP-057, '
                  'EMP-058 ngày 10/12, EMP-059 sang YE Manager-Missing; sau S-YE2026L1', dt.date(2026, 12, 16), ye_late_2026, 'INC-7'))
