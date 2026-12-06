"""Which cycle menu 3 works on, when goals can be given or submitted, and the due dates (brief INC-05).

- A campus runs one cycle a year (DR-41); goals are given and submitted while it is Active or Mid-Year, until the end
  of the Mid-Year close date (31/07/2026): after that nobody new gets a goal sheet and an Exception stays (BR-13.3,
  DR-24); a goal sheet still Assigned then is submitted by the system in INC-6 (BR-43.6).
- Due date of every assignment (BR-13.2 formula, brief INC-05): max(goal deadline, day + goal_resubmit_days), never
  after the Mid-Year close. First Apply on 15/01/2026 -> 28/02/2026; a person who joins on 15/06 -> 22/06.
- Due date after a re-apply (BR-39.4): max(goal deadline, day + goal_resubmit_days): 15/03/2026 -> 22/03/2026."""
import datetime as dt

from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from app.core.dates import resubmit_due
from app.data.config_tables import AppraisalCycle, AppraisalPolicy
from app.data.goal_tables import GoalSheet
from app.services.cycle.stage import RUNNING, label

OPEN_FOR_GOALS = ('Active', 'Mid-Year')


def running(db: Session, org: str) -> AppraisalCycle | None:
    """The cycle the campus runs now (activated, not Closed; the latest year if two overlap)."""
    q = (select(AppraisalCycle).where(AppraisalCycle.org_code == org, AppraisalCycle.status.in_(RUNNING))
         .order_by(AppraisalCycle.appraisal_year.desc(), AppraisalCycle.id.desc()))
    return db.scalars(q).first()


def policy_of(db: Session, c: AppraisalCycle) -> AppraisalPolicy:
    return db.get(AppraisalPolicy, c.policy_code)


def started(db: Session, c: AppraisalCycle) -> bool:
    """The campus gave goals in this cycle at least once (lần giao đầu, BR-13.2; BR-35.10)."""
    return bool(db.scalar(select(exists(select(GoalSheet.goal_sheet_id).where(GoalSheet.cycle_id == c.id)))))


def assign_block(c: AppraisalCycle | None, day: dt.date) -> tuple[str, str] | None:
    """Why goals cannot be given in this cycle today, else None."""
    if c is None:
        return 'TR', 'Campus chưa có chu kỳ đang chạy: kích hoạt chu kỳ ở menu 8.2 trước'
    if c.status not in OPEN_FOR_GOALS:
        return 'TR', f'{label(c)} đang {c.status}: chỉ giao mục tiêu khi chu kỳ Active hoặc Mid-Year'
    if day > c.my_close_date:
        return 'DR-24', (f'Đã qua ngày đóng Mid-Year {c.my_close_date:%d/%m/%Y} của {label(c)}: không giao mục tiêu nữa, '
                         'goal sheet Exception giữ nguyên và nhân viên đó không được đánh giá trong chu kỳ (BR-13.3, DR-24)')
    return None


def submit_block(c: AppraisalCycle, day: dt.date) -> tuple[str, str] | None:
    """Why goals cannot be submitted in this cycle today (BR-15, BR-43.6), else None."""
    if c.status not in OPEN_FOR_GOALS:
        return 'TR', f'{label(c)} đang {c.status}: không nộp mục tiêu được'
    if day > c.my_close_date:
        return 'BR-43.6', f'Đã qua ngày đóng Mid-Year {c.my_close_date:%d/%m/%Y}: hệ thống nộp thay mục tiêu đang được giao'
    return None


def goal_due(db: Session, c: AppraisalCycle, day: dt.date) -> dt.date:
    """Reminder deadline of a goal sheet given on `day` (BR-13.2)."""
    return min(resubmit_due(c.goal_deadline, day, policy_of(db, c).goal_resubmit_days), c.my_close_date)


def reapply_due(db: Session, c: AppraisalCycle, day: dt.date) -> dt.date:
    """Hạn Submit lại after a re-apply on `day` (BR-39.4)."""
    return resubmit_due(c.goal_deadline, day, policy_of(db, c).goal_resubmit_days)
