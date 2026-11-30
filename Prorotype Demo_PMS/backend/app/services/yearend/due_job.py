"""Daily job (order 20, locks, core/jobs.py): the Year-End self rating of a person locks the day after his due date (31/10,
or the extended date) when he did not submit (BR-34.2, PM-24, statuses.yaml date_self_due_passed; brief INC-07 AC-a7).

- MY Completed → YE Self-Missing; flag "Thiếu self-rating" (self_missing = Y); the self level is 5B on every KPI.
- What he saved as a draft (numbers, nhận xét, files, Tổng kết) stays, locked, seen only by him (window.py, visibility.py).
- The L1 box of a Manual KPI stays empty for the L1 (BR-18.2); the L1 rates as usual (INC-7b).
Selected by state (cycle in Year-End or later, goal sheet still MY Completed, due date before today), so a long clock jump
never skips anybody and a second run changes nothing."""
import datetime as dt

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core import jobs, state_machine
from app.core.context import SYSTEM
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.services.goal import build
from app.services.yearend import window

AFTER_START = ('Year-End', 'Normalization', 'Published')
FIVE_B = '5B'


def lock_sheet(db: Session, c: AppraisalCycle, gs: GoalSheet) -> None:
    for line in build.lines(db, gs):
        line.ye_self_level = FIVE_B
    gs.self_missing = 'Y'
    state_machine.transition(db, 'Goal Sheet', gs, gs.goal_sheet_id, 'date_self_due_passed', SYSTEM, 'SYS',
                             reason=f'Hết hạn tự đánh giá Year-End {window.d(window.due(c, gs))} mà chưa Submit: phần tự đánh giá tính 5B (BR-34.2)')
    gs.revision += 1


def run(db: Session, day: dt.date) -> int:
    q = (select(GoalSheet, AppraisalCycle).join(AppraisalCycle, AppraisalCycle.id == GoalSheet.cycle_id)
         .where(AppraisalCycle.status.in_(AFTER_START), GoalSheet.status == 'MY Completed',
                func.coalesce(GoalSheet.self_due_date, AppraisalCycle.ye_self_due) < day)
         .order_by(GoalSheet.goal_sheet_id))
    n = 0
    for gs, c in db.execute(q).all():
        lock_sheet(db, c, gs)
        n += 1
    db.flush()
    return n


jobs.register(jobs.Job('yearend_self_due', jobs.ORDER_LOCK, run, 'INC-7'))
