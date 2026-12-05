"""Seed layer L4 (INC-6, decision 0009 F3 / G3, CR-001): the Mid-Year of cycle 2025, which is already Closed in the xlsx.
The 43 goal sheets of L3 (Goal Submitted) get a full Mid-Year: self rating and L1 rating on every KPI, then the close of
31/07/2025 → MY Completed without flag. INC-7 .. INC-8 load Year-End, normalization and publish.

Numbers come from the sample generator (services/rating/sample.py, fixed seed: same data after every reset) and the
same progress / suggestion code as the screens, so each level equals the suggestion of its box (no nhận xét needed).
The L1 box of a Manual KPI starts from the employee's number (BR-18.2) and the L1 picks the same level most of the time.
The employee submits between 02/06 and 19/06/2025, the L1 (Reports To at load, decision 0009 F3) between 22/06 and
14/07/2025; History rows carry those dates. Each side has its five Tổng kết boxes filled (sample text, saved when that side
submitted: decision 0031 B2, CR-028). No comments for 2025."""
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

TZ = ZoneInfo('Asia/Ho_Chi_Minh')
YEAR = 2025
EXPECTED_L4 = {'my_completed_2025': 43}


def _times(emp_code: str) -> tuple[dt.datetime, dt.datetime, dt.datetime]:
    n = int(emp_code.split('-')[-1])
    self_at = dt.datetime(2025, 6, 2, 9, 0, tzinfo=TZ) + dt.timedelta(days=n % 18, minutes=n)
    l1_at = dt.datetime(2025, 6, 22, 14, 0, tzinfo=TZ) + dt.timedelta(days=n % 23, minutes=n)
    return self_at, l1_at, dt.datetime(2025, 8, 1, 0, 5, tzinfo=TZ)


def _audit(db: Session, gs: GoalSheet, event: str, before: str, after: str, emp: str | None, role: str, at: dt.datetime) -> None:
    db.add(AuditLog(entity='Goal Sheet', entity_key=gs.goal_sheet_id, event=event, from_status=before, to_status=after,
                    actor_emp=emp, actor_role=role, reason='Dữ liệu nạp chu kỳ 2025' if role == 'SYS' else None,
                    biz_date=at.date(), biz_at=at, real_at=dt.datetime.now(TZ)))


def _rate_lines(db: Session, gs: GoalSheet) -> None:
    for x in db.scalars(select(GoalLine).where(GoalLine.goal_sheet_id == gs.goal_sheet_id)):
        key = f'MY-{YEAR}-{gs.emp_code}-{x.kpi_code}'
        x.my_self_achievement, x.my_self_level = sample.rate(x, 'MY', key)
        if x.auto_rating == 'Y':
            x.my_l1_achievement, x.my_l1_level = x.my_self_achievement, x.my_self_level     # same synced number (BR-18.1)
        else:
            x.my_l1_achievement, x.my_l1_level = sample.near(x, 'MY', key + '-L1', x.my_self_level)


def seed_l4(db: Session) -> dict[str, int]:
    q = (select(GoalSheet).join(AppraisalCycle, AppraisalCycle.id == GoalSheet.cycle_id)
         .where(AppraisalCycle.appraisal_year == YEAR, GoalSheet.status == 'Goal Submitted').order_by(GoalSheet.goal_sheet_id))
    for gs in db.scalars(q):
        _rate_lines(db, gs)
        self_at, l1_at, closed_at = _times(gs.emp_code)
        gs.my_self_submitted_at, gs.my_l1_submitted_at, gs.my_l1_submitted_by = self_at, l1_at, gs.l1_emp_code
        for side, who, at in (('Employee', gs.emp_code, self_at), ('L1', gs.l1_emp_code, l1_at)):
            db.add(ReviewSummary(goal_sheet_id=gs.goal_sheet_id, phase='MY', side=side, saved_by=who, saved_at=at,
                                 **summary_text.boxes(gs.emp_code, side)))
        _audit(db, gs, 'submit_my_self', 'Goal Submitted', 'MY Self-Rated', gs.emp_code, 'EMP', self_at)
        _audit(db, gs, 'submit_my_l1', 'MY Self-Rated', 'MY Manager-Rated', gs.l1_emp_code, 'L1', l1_at)
        _audit(db, gs, 'date_my_close', 'MY Manager-Rated', 'MY Completed', None, 'SYS', closed_at)
        gs.status, gs.updated_by, gs.updated_at = 'MY Completed', gs.l1_emp_code, l1_at
    db.flush()
    n = db.scalar(select(func.count()).select_from(GoalSheet).join(AppraisalCycle, AppraisalCycle.id == GoalSheet.cycle_id)
                  .where(AppraisalCycle.appraisal_year == YEAR, GoalSheet.status == 'MY Completed'))
    return {'my_completed_2025': n}
