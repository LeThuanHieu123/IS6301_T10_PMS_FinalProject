"""Seed layer L5 (INC-7b, decision 0009 F3 / G3, CR-001): the Year-End of cycle 2025, which is already Closed in the xlsx.
The 43 goal sheets of L4 (MY Completed) get a full Year-End: self rating and L1 rating on every KPI, then the score before
normalization with the weights of POL-2025 (20 : 80) by the same engine as the screens (services/yearend/scoring.py), so
they are Pre-Normalized. Normalization and publish of 2025 are INC-8.

Numbers come from the sample generator (services/rating/sample.py, fixed seed: same data after every reset) and the same
progress / suggestion code as the screens, so each level equals the suggestion of its box (no nhận xét needed). The L1 box of
an Automation KPI keeps the synced number (BR-18.1); a Manual KPI starts from the employee's number and the L1 picks the same
level most of the time (BR-18.2). The employee submits between 01/10 and 25/10/2025, the L1 (Reports To at load) between 03/11
and 27/11/2025; History rows carry those dates. Each side has its five nhận xét tổng kết, as its Submit needs (BR-47.5;
data/seed/summary_text.py). No talk L1 ↔ HR for 2025."""
import datetime as dt
from zoneinfo import ZoneInfo

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.data.config_tables import AppraisalCycle
from app.data.feedback_tables import ReviewSummary
from app.data.goal_tables import GoalLine, GoalSheet
from app.data.seed import summary_text
from app.data.system_tables import AuditLog
from app.services.rating import sample
from app.services.yearend import scoring

TZ = ZoneInfo('Asia/Ho_Chi_Minh')
YEAR = 2025
EXPECTED_L5 = {'pre_normalized_2025': 43}


def _audit(db: Session, gs: GoalSheet, event: str, before: str, after: str, emp: str | None, role: str, at: dt.datetime) -> None:
    db.add(AuditLog(entity='Goal Sheet', entity_key=gs.goal_sheet_id, event=event, from_status=before, to_status=after,
                    actor_emp=emp, actor_role=role, reason='Dữ liệu nạp chu kỳ 2025' if role == 'SYS' else None,
                    biz_date=at.date(), biz_at=at, real_at=dt.datetime.now(TZ)))


def _rate_lines(db: Session, gs: GoalSheet) -> None:
    for x in db.scalars(select(GoalLine).where(GoalLine.goal_sheet_id == gs.goal_sheet_id)):
        key = f'YE-{YEAR}-{gs.emp_code}-{x.kpi_code}'
        x.ye_self_achievement, x.ye_self_level = sample.rate(x, 'YE', key)
        if x.auto_rating == 'Y':
            x.ye_l1_achievement, x.ye_l1_level = x.ye_self_achievement, x.ye_self_level     # same synced number (BR-18.1)
        else:
            x.ye_l1_achievement, x.ye_l1_level = sample.near(x, 'YE', key + '-L1', x.ye_self_level)


def seed_l5(db: Session) -> dict[str, int]:
    q = (select(GoalSheet).join(AppraisalCycle, AppraisalCycle.id == GoalSheet.cycle_id)
         .where(AppraisalCycle.appraisal_year == YEAR, GoalSheet.status == 'MY Completed').order_by(GoalSheet.goal_sheet_id))
    for gs in db.scalars(q):
        _rate_lines(db, gs)
        n = int(gs.emp_code.split('-')[-1])
        self_at = dt.datetime(2025, 10, 1, 9, 0, tzinfo=TZ) + dt.timedelta(days=n % 25, minutes=n)
        l1_at = dt.datetime(2025, 11, 3, 14, 0, tzinfo=TZ) + dt.timedelta(days=n % 25, minutes=n)
        r = scoring.result(db, gs)
        for x in db.scalars(select(GoalLine).where(GoalLine.goal_sheet_id == gs.goal_sheet_id)):
            x.ye_kpi_score = r['kpis'][x.kpi_code]['score']
        gs.ye_self_score, gs.ye_l1_score, gs.pre_norm_score, gs.pre_norm_level = r['self_total'], r['l1_total'], r['total'], r['level']
        gs.ye_l1_submitted_by = gs.l1_emp_code
        for side, who, at in (('Employee', gs.emp_code, self_at), ('L1', gs.l1_emp_code, l1_at)):
            db.add(ReviewSummary(goal_sheet_id=gs.goal_sheet_id, phase='YE', side=side, saved_by=who, saved_at=at,
                                 **summary_text.boxes(gs.emp_code, side, phase='YE')))
        _audit(db, gs, 'submit_ye_self', 'MY Completed', 'YE Self-Rated', gs.emp_code, 'EMP', self_at)
        _audit(db, gs, 'submit_ye_l1', 'YE Self-Rated', 'YE Manager-Rated', gs.l1_emp_code, 'L1', l1_at)
        _audit(db, gs, 'calculate_score_pre_normalization', 'YE Manager-Rated', 'Pre-Normalized', None, 'SYS', l1_at)
        gs.status, gs.updated_by, gs.updated_at = 'Pre-Normalized', gs.l1_emp_code, l1_at
    db.flush()
    n = db.scalar(select(func.count()).select_from(GoalSheet).join(AppraisalCycle, AppraisalCycle.id == GoalSheet.cycle_id)
                  .where(AppraisalCycle.appraisal_year == YEAR, GoalSheet.status == 'Pre-Normalized'))
    return {'pre_normalized_2025': n}
