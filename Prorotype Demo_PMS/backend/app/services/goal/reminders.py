"""Daily job (order 40, reminders, core/jobs.py): a re-applied goal sheet still not submitted after its hạn Submit lại
gets RESUBMIT_OVERDUE on the days of its 8.4 setting (default 1 and 3 days after the due date) to the employee and the
Campus HR of the campus (BR-39.8); for a goal sheet of a Campus HR, Corporate HR instead (DR-29, brief INC-05).
Example TS-27.1 variant: hạn Submit lại 22/03/2026, still Assigned -> reminders on 23/03 and 25/03."""
import datetime as dt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import jobs
from app.core.roles import campus_hr_codes
from app.data.config_tables import AppraisalCycle, NotificationSetting
from app.data.goal_tables import GoalSheet
from app.data.org_tables import Employee
from app.services.access.hr_people import campus_hr, corporate_hr_for_campus
from app.services.cycle.stage import RUNNING
from app.services.notify.schedule import is_reminder_day
from app.services.notify.send import notify

CODE = 'RESUBMIT_OVERDUE'


def hr_of(db: Session, gs: GoalSheet) -> list[str]:
    """HR people who handle a goal sheet: Corporate HR for a Campus HR's own goal sheet (DR-29), else the campus HR."""
    if gs.emp_code in campus_hr_codes(db):
        return corporate_hr_for_campus(db, gs.calibration_pool)
    return [x for x in campus_hr(db, gs.calibration_pool) if x != gs.emp_code]


def run(db: Session, day: dt.date) -> int:
    setting = db.get(NotificationSetting, CODE)
    offsets = list(setting.offset_days or []) if setting else []
    q = (select(GoalSheet).join(AppraisalCycle, AppraisalCycle.id == GoalSheet.cycle_id)
         .where(GoalSheet.status == 'Assigned', GoalSheet.resubmit_due.is_not(None), AppraisalCycle.status.in_(RUNNING))
         .order_by(GoalSheet.goal_sheet_id))
    sent = 0
    for gs in db.scalars(q):
        if is_reminder_day(gs.resubmit_due, offsets, day):
            emp = db.get(Employee, gs.emp_code)
            values = {'nhân viên': emp.full_name, 'chu kỳ': gs.cycle_code, 'hạn': f'{gs.resubmit_due:%d/%m/%Y}'}
            sent += notify(db, CODE, [gs.emp_code, *hr_of(db, gs)], values, f'/goal-setting/{gs.goal_sheet_id}') > 0
    db.flush()
    return sent


jobs.register(jobs.Job('goal_resubmit_reminder', jobs.ORDER_REMIND, run, 'INC-5'))
