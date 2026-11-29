"""Daily job runner (design 01 §3, 04 §7). The clock only moves forward; each (job, day) runs once.

Order inside a day is fixed by the `order` group:
  10 cycle status changes, 20 locks and auto-close, 30 auto-reject at lock date, 40 reminders.
Job functions select records by state (due date passed and not yet processed), so jumping the clock never skips work.
"""
import datetime as dt
from collections.abc import Callable
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import clock
from app.core.errors import RuleError
from app.data.system_tables import JobRun

ORDER_CYCLE, ORDER_LOCK, ORDER_REJECT, ORDER_REMIND = 10, 20, 30, 40


@dataclass(frozen=True)
class Job:
    code: str
    order: int
    run: Callable[[Session, dt.date], int]     # returns number of records changed
    owner: str                                 # INC-x that registered it


_REGISTRY: dict[str, Job] = {}


def register(job: Job) -> None:
    if job.order not in (ORDER_CYCLE, ORDER_LOCK, ORDER_REJECT, ORDER_REMIND):
        raise ValueError(f'Unknown job order {job.order}')
    _REGISTRY[job.code] = job


def registered() -> list[Job]:
    return sorted(_REGISTRY.values(), key=lambda j: (j.order, j.code))


def run_day(db: Session, day: dt.date) -> list[tuple[str, int]]:
    done = []
    for job in registered():
        exists = db.scalar(select(JobRun.id).where(JobRun.job_code == job.code, JobRun.run_date == day))
        if exists:
            continue
        affected = job.run(db, day)
        db.add(JobRun(job_code=job.code, run_date=day, affected=affected, real_at=clock.real_now()))
        db.flush()
        done.append((job.code, affected))
    return done


def advance_to(db: Session, target: dt.date) -> list[tuple[dt.date, str, int]]:
    """Move the system date forward to target, running each day in order. Going back is refused (use reset-demo)."""
    current = clock.today(db)
    if target < current:
        raise RuleError('DEMO', f'Đồng hồ demo chỉ chạy tới. Muốn về {target:%d/%m/%Y} thì reset-demo rồi chạy lại.')
    log = []
    day = current
    while day < target:
        day += dt.timedelta(days=1)
        clock.set_today(db, day)
        log += [(day, code, n) for code, n in run_day(db, day)]
    return log
