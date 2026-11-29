"""System (demo) date. Every business date comparison goes through today(); business timestamps use now() (ADR-04, ADR-10)."""
import datetime as dt
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.core.config import settings
from app.data.system_tables import SystemClock

TZ = ZoneInfo('Asia/Ho_Chi_Minh')


def _row(db: Session) -> SystemClock:
    row = db.get(SystemClock, 1)
    if row is None:
        row = SystemClock(id=1, today=settings.start_date)
        db.add(row)
        db.flush()
    return row


def today(db: Session) -> dt.date:
    return _row(db).today


def now(db: Session) -> dt.datetime:
    """System date + real time of day (ADR-10): days waited follow the demo clock, order within a day stays real."""
    real = dt.datetime.now(TZ)
    return dt.datetime.combine(today(db), real.timetz())


def real_now() -> dt.datetime:
    return dt.datetime.now(TZ)


def set_today(db: Session, day: dt.date) -> None:
    """Internal: only jobs.advance_to and reset may call this."""
    _row(db).today = day
    db.flush()
