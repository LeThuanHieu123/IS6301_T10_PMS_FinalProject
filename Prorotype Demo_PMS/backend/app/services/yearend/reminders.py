"""Daily job (order 40, reminders): YE_SELF_REMINDER on the days of its 8.4 setting around the due date of each person
(31/10, or the extended date; default −3 and 0 days, BR-34.1), to each employee whose goal sheet still waits for his
Year-End self rating (MY Completed) while the cycle is in Year-End."""
import datetime as dt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import jobs
from app.data.config_tables import AppraisalCycle, NotificationSetting
from app.data.goal_tables import GoalSheet
from app.services.notify.schedule import is_reminder_day
from app.services.notify.send import notify
from app.services.yearend import window

CODE = 'YE_SELF_REMINDER'


def offsets(db: Session) -> list[int]:
    s = db.get(NotificationSetting, CODE)
    return list(s.offset_days or []) if s else []


def send(db: Session, gs: GoalSheet, due: dt.date) -> int:
    return notify(db, CODE, [gs.emp_code], {'chu kỳ': gs.cycle_code, 'hạn': window.d(due)}, f'/my-review?cycle={gs.cycle_code}')


def after_extension(db: Session, gs: GoalSheet, old: dt.date, new: dt.date, day: dt.date) -> int:
    """The job of the day already ran with the old due date: an extension made on a reminder day of the new date sends that
    reminder now, unless the old date already had one today (G4.7a F4; e.g. 03/11 extended to 06/11 → the −3 of 06/11)."""
    days = offsets(db)
    return send(db, gs, new) if is_reminder_day(new, days, day) and not is_reminder_day(old, days, day) else 0


def run(db: Session, day: dt.date) -> int:
    days, sent = offsets(db), 0
    q = (select(GoalSheet, AppraisalCycle).join(AppraisalCycle, AppraisalCycle.id == GoalSheet.cycle_id)
         .where(AppraisalCycle.status == window.OPEN, GoalSheet.status == 'MY Completed').order_by(GoalSheet.goal_sheet_id))
    for gs, c in db.execute(q).all():
        due = window.due(c, gs)
        if is_reminder_day(due, days, day):
            sent += send(db, gs, due) > 0
    db.flush()
    return sent


jobs.register(jobs.Job('yearend_self_reminder', jobs.ORDER_REMIND, run, 'INC-7'))
