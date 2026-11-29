"""Daily job (order 40, reminders, core/jobs.py): a goal sheet still Assigned is reminded around its hạn nộp mục tiêu
(goal_due, BR-13.2) on the days of its 8.4 setting GOAL_SUBMIT_REMINDER (default 3 days before, the day, 7 and 14 days
after; CR-021, decision 0022 B5), to the employee only, never after the Mid-Year close (31/07: the system submits for
him, BR-43.6). A goal sheet being re-applied (it has a hạn Submit lại) gets RESUBMIT_OVERDUE instead (reminders.py).
Example: EMP-022 (hạn 28/02/2026, still Assigned) gets it on 25/02, 28/02, 07/03 and 14/03; a person given goals on
10/04 (hạn 17/04) on 14/04, 17/04, 24/04 and 01/05."""
import datetime as dt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import jobs
from app.data.config_tables import AppraisalCycle, NotificationSetting
from app.data.goal_tables import GoalSheet
from app.services.cycle.stage import RUNNING
from app.services.notify.schedule import is_reminder_day
from app.services.notify.send import notify

CODE = 'GOAL_SUBMIT_REMINDER'


def run(db: Session, day: dt.date) -> int:
    setting = db.get(NotificationSetting, CODE)
    offsets = list(setting.offset_days or []) if setting else []
    q = (select(GoalSheet, AppraisalCycle).join(AppraisalCycle, AppraisalCycle.id == GoalSheet.cycle_id)
         .where(GoalSheet.status == 'Assigned', GoalSheet.goal_due.is_not(None), GoalSheet.resubmit_due.is_(None),
                AppraisalCycle.status.in_(RUNNING), AppraisalCycle.my_close_date >= day)
         .order_by(GoalSheet.goal_sheet_id))
    sent = 0
    for gs, c in db.execute(q):
        if is_reminder_day(gs.goal_due, offsets, day):
            values = {'chu kỳ': gs.cycle_code, 'hạn': f'{gs.goal_due:%d/%m/%Y}', 'ngày đóng': f'{c.my_close_date:%d/%m/%Y}'}
            sent += notify(db, CODE, [gs.emp_code], values, f'/goal-setting/{gs.goal_sheet_id}') > 0
    db.flush()
    return sent


jobs.register(jobs.Job('goal_submit_reminder', jobs.ORDER_REMIND, run, 'INC-5'))
