"""Daily job (order 40, reminders): Mid-Year reminders on the days of their 8.4 setting (BR-43.1, BR-32.5), never
after the Mid-Year close (31/07). Nothing is blocked on 20/06 or 15/07: they are only reminder dates.

- MY_SELF_REMINDER around the self-rating date (CYC-2026: 17/06, 20/06, 27/06, 04/07 with the default schedule) to each
  employee whose goal sheet is not self-rated yet (Assigned: submit goals first; Goal Submitted).
- MY_L1_REMINDER around the L1 date (12/07, 15/07, 22/07) to each person rating now (L1, or the backup of an L1 who
  left, BR-45.2) who still has goal sheets waiting for him (MY Self-Rated), with their number."""
import datetime as dt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import jobs
from app.data.config_tables import AppraisalCycle, NotificationSetting
from app.data.goal_tables import GoalSheet
from app.services.midyear import rater
from app.services.notify.schedule import is_reminder_day
from app.services.notify.send import notify


def _offsets(db: Session, code: str) -> list[int]:
    s = db.get(NotificationSetting, code)
    return list(s.offset_days or []) if s else []


def _open_cycles(db: Session, day: dt.date) -> list[AppraisalCycle]:
    return list(db.scalars(select(AppraisalCycle).where(AppraisalCycle.status == 'Mid-Year', AppraisalCycle.my_close_date >= day)))


def run_self(db: Session, day: dt.date) -> int:
    offsets, sent = _offsets(db, 'MY_SELF_REMINDER'), 0
    for c in _open_cycles(db, day):
        if not is_reminder_day(c.my_self_due, offsets, day):
            continue
        q = select(GoalSheet).where(GoalSheet.cycle_id == c.id, GoalSheet.status.in_(('Assigned', 'Goal Submitted')))
        for gs in db.scalars(q.order_by(GoalSheet.goal_sheet_id)):
            values = {'chu kỳ': gs.cycle_code, 'hạn': f'{c.my_self_due:%d/%m/%Y}', 'ngày đóng': f'{c.my_close_date:%d/%m/%Y}'}
            sent += notify(db, 'MY_SELF_REMINDER', [gs.emp_code], values, f'/my-review?cycle={gs.cycle_code}') > 0
    db.flush()
    return sent


def run_l1(db: Session, day: dt.date) -> int:
    offsets, sent = _offsets(db, 'MY_L1_REMINDER'), 0
    for c in _open_cycles(db, day):
        if not is_reminder_day(c.my_l1_due, offsets, day):
            continue
        waiting: dict[str, int] = {}
        for gs in db.scalars(select(GoalSheet).where(GoalSheet.cycle_id == c.id, GoalSheet.status == 'MY Self-Rated')):
            who, _ = rater.rater_of(db, gs)
            if who:
                waiting[who] = waiting.get(who, 0) + 1
        for who, n in sorted(waiting.items()):
            values = {'chu kỳ': c.cycle_code, 'hạn': f'{c.my_l1_due:%d/%m/%Y}', 'số người': str(n)}
            sent += notify(db, 'MY_L1_REMINDER', [who], values, f'/team-review?cycle={c.cycle_code}') > 0
    db.flush()
    return sent


jobs.register(jobs.Job('midyear_self_reminder', jobs.ORDER_REMIND, run_self, 'INC-6'))
jobs.register(jobs.Job('midyear_l1_reminder', jobs.ORDER_REMIND, run_l1, 'INC-6'))
