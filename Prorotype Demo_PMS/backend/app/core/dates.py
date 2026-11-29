"""Date helpers with golden tests (design 04 §7, plan 3.4). Pure functions; no database.

Conventions:
  'from day X'        -> a job acts on day X            (e.g. cycle enters Mid-Year on 01/06)
  'until end of day X'-> a job acts on day X + 1        (e.g. Mid-Year closes on 01/08; L1 max date 15/12 locks on 16/12)
  working days        -> Monday - Friday, no public holidays yet (open question Q-15)
"""
import datetime as dt


def day_after(day: dt.date) -> dt.date:
    """Day on which a 'until end of day X' deadline is enforced."""
    return day + dt.timedelta(days=1)


def add_working_days(start: dt.date, n: int) -> dt.date:
    """start + n working days (Mon-Fri). 31/10/2026 (Saturday) + 5 = 06/11/2026 (BR-34.1)."""
    day, left = start, n
    while left > 0:
        day += dt.timedelta(days=1)
        if day.weekday() < 5:
            left -= 1
    return day


def goal_lock_date(my_start: dt.date, goal_lock_days: int) -> dt.date:
    """First day re-apply is blocked = Mid-Year start - goal_lock_days (BR-39.3). 01/06/2026 - 30 = 02/05/2026."""
    return my_start - dt.timedelta(days=goal_lock_days)


def last_reapply_day(my_start: dt.date, goal_lock_days: int) -> dt.date:
    """Last day the campus current version may still change = lock date - 1 (01/05/2026)."""
    return goal_lock_date(my_start, goal_lock_days) - dt.timedelta(days=1)


def resubmit_due(goal_deadline: dt.date, reapplied_on: dt.date, goal_resubmit_days: int) -> dt.date:
    """max(goal deadline, re-apply date + goal_resubmit_days) (BR-39.4)."""
    return max(goal_deadline, reapplied_on + dt.timedelta(days=goal_resubmit_days))


def parse_vn(s: str) -> dt.date:
    """'dd/mm/yyyy' -> date (format used in the xlsx)."""
    return dt.datetime.strptime(s.strip(), '%d/%m/%Y').date()
