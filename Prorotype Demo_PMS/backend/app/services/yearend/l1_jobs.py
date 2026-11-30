"""Daily jobs of the Year-End L1 side (brief INC-07 "INC-7b" AC-b8; BR-44.1 - BR-44.3, PM-26; 8.4 YE_L1_REMINDER,
YE_L1_LATE_REMINDER).

- Lock (order 20): the day after the latest date of the policy (l1_late_last_date, POL-2026: 15/12/2026) a goal sheet still
  waiting for its L1 (YE Self-Rated, YE Self-Missing) → YE Manager-Missing (date_l1_max_passed), flag "Thiếu L1 rating"
  (l1_missing = Y); the L1 draft stays, locked; no score, not in normalization. Selected by state, so a clock jump never skips
  anybody and a second run changes nothing.
- Reminders (order 40), only reminders, nobody rates in the L1's place (BR-44.2): YE_L1_REMINDER around 30/11 (−3, 0) to each
  person rating now who still has people waiting; YE_L1_LATE_REMINDER after 30/11 (+1, +7, +14) until the latest date, to that
  person and to the Campus HR of the campus, with the number of people (for Campus HR without the goal sheets of a
  Campus HR, BR-36.9, DR-29)."""
import datetime as dt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import jobs, state_machine
from app.core.context import SYSTEM
from app.core.roles import campus_hr_codes
from app.data.config_tables import AppraisalCycle, NotificationSetting
from app.data.goal_tables import GoalSheet
from app.services.access.hr_people import campus_hr
from app.services.midyear import rater
from app.services.notify.schedule import is_reminder_day
from app.services.notify.send import notify
from app.services.yearend import window

STAGES = ('Year-End', 'Normalization', 'Published')


def _waiting(db: Session, c: AppraisalCycle) -> list[GoalSheet]:
    q = select(GoalSheet).where(GoalSheet.cycle_id == c.id, GoalSheet.status.in_(window.L1_WAITING)).order_by(GoalSheet.goal_sheet_id)
    return list(db.scalars(q))


def lock(db: Session, day: dt.date) -> int:
    n = 0
    for c in db.scalars(select(AppraisalCycle).where(AppraisalCycle.status.in_(STAGES)).order_by(AppraisalCycle.id)):
        last = window.l1_last(db, c)
        if day <= last:
            continue
        for gs in _waiting(db, c):
            gs.l1_missing = 'Y'
            state_machine.transition(db, 'Goal Sheet', gs, gs.goal_sheet_id, 'date_l1_max_passed', SYSTEM, 'SYS',
                                     reason=f'Quá hạn đánh giá tối đa {window.d(last)} mà L1 chưa Submit (BR-44.3)')
            gs.revision += 1
            n += 1
    db.flush()
    return n


def _offsets(db: Session, code: str) -> list[int]:
    s = db.get(NotificationSetting, code)
    return list(s.offset_days or []) if s else []


def _count(db: Session, c: AppraisalCycle) -> dict[str, int]:
    out: dict[str, int] = {}
    for gs in _waiting(db, c):
        who, _ = rater.rater_of(db, gs)
        if who:
            out[who] = out.get(who, 0) + 1
    return out


def remind(db: Session, day: dt.date) -> int:
    on_time, late, sent = _offsets(db, 'YE_L1_REMINDER'), _offsets(db, 'YE_L1_LATE_REMINDER'), 0
    for c in db.scalars(select(AppraisalCycle).where(AppraisalCycle.status.in_(window.L1_STAGES)).order_by(AppraisalCycle.id)):
        last = window.l1_last(db, c)
        if day > last:
            continue
        due = {'chu kỳ': c.cycle_code, 'hạn': window.d(c.ye_l1_due)}
        if is_reminder_day(c.ye_l1_due, on_time, day):
            for who, n in sorted(_count(db, c).items()):
                sent += notify(db, 'YE_L1_REMINDER', [who], {**due, 'số người': str(n)}, f'/team-review?cycle={c.cycle_code}') > 0
        if is_reminder_day(c.ye_l1_due, late, day) and day > c.ye_l1_due:
            waiting = _count(db, c)
            values = {**due, 'hạn tối đa': window.d(last)}
            for who, n in sorted(waiting.items()):
                sent += notify(db, 'YE_L1_LATE_REMINDER', [who], {**values, 'số người': str(n)}, f'/team-review?cycle={c.cycle_code}') > 0
            hr_sheets = campus_hr_codes(db)                 # goal sheets of a Campus HR are not theirs to count (BR-36.9, DR-29)
            total = sum(1 for gs in _waiting(db, c) if gs.emp_code not in hr_sheets)
            if total:
                sent += notify(db, 'YE_L1_LATE_REMINDER', campus_hr(db, c.org_code), {**values, 'số người': str(total)},
                               f'/goal-setting?cycle={c.cycle_code}') > 0
    db.flush()
    return sent


jobs.register(jobs.Job('yearend_l1_max_due', jobs.ORDER_LOCK, lock, 'INC-7'))
jobs.register(jobs.Job('yearend_l1_reminder', jobs.ORDER_REMIND, remind, 'INC-7'))
