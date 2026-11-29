"""Daily job (order 20, locks and auto-close, core/jobs.py): the system closes Mid-Year the day after the close date of
the cycle (CYC-2026: on 01/08/2026; BR-43.3, PM-25, statuses.yaml date_my_close).

- Goal sheets Assigned, Goal Submitted, MY Self-Rated, MY Manager-Rated → MY Completed. Exception stays (BR-43.3).
- A goal sheet still Assigned: the system submits the goals it was given ("Hệ thống nộp thay", goal_submitted_by = SYS)
  then MY Completed (BR-43.6), for everybody, joiners too.
- Flag "Mid-Year chưa hoàn tất" when the self rating or the L1 rating was not submitted (BR-43.4); never blocks Year-End
  (BR-43.5). Drafts not submitted stay as they are, locked, seen only by their writer (brief INC-06).
Selected by state (cycle past its close date, goal sheet in one of the four statuses), so a long clock jump never skips
work and a second run changes nothing."""
import datetime as dt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import clock, jobs, state_machine
from app.core.context import SYSTEM
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet

OPEN = ('Assigned', 'Goal Submitted', 'MY Self-Rated', 'MY Manager-Rated')
SYS_SUBMIT = 'SYS'


def close_sheet(db: Session, gs: GoalSheet) -> None:
    before = gs.status
    reason = 'Hết ngày đóng Mid-Year (BR-43.3)'
    if before == 'Assigned':
        gs.goal_submitted_at, gs.goal_submitted_by = clock.now(db), SYS_SUBMIT
        reason = 'Hệ thống nộp thay mục tiêu đang được giao rồi đóng Mid-Year (BR-43.6)'
    if before != 'MY Manager-Rated':
        gs.my_incomplete = 'Y'
    state_machine.transition(db, 'Goal Sheet', gs, gs.goal_sheet_id, 'date_my_close', SYSTEM, 'SYS', reason=reason)
    gs.revision += 1


def run(db: Session, day: dt.date) -> int:
    q = (select(GoalSheet).join(AppraisalCycle, AppraisalCycle.id == GoalSheet.cycle_id)
         .where(AppraisalCycle.my_close_date < day, AppraisalCycle.status != 'Closed', GoalSheet.status.in_(OPEN))
         .order_by(GoalSheet.goal_sheet_id))
    n = 0
    for gs in db.scalars(q):
        close_sheet(db, gs)
        n += 1
    db.flush()
    return n


jobs.register(jobs.Job('midyear_close', jobs.ORDER_LOCK, run, 'INC-6'))
