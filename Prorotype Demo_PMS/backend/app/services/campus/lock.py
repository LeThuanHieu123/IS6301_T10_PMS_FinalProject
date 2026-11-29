"""Lock date of the adjustment window (BR-39.3, BR-39.6, docx 5.2 E): from the lock date of the campus cycle that is
running (not Draft, not Closed) until that cycle is Closed, the bản đang dùng of the campus cannot change. Example:
CYC-2026 C03 (POL-2026, Mid-Year 01/06/2026 - 30 days) locks from 02/05/2026."""
import datetime as dt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.data.config_tables import AppraisalCycle


def locked_by(db: Session, org: str, day: dt.date) -> AppraisalCycle | None:
    q = (select(AppraisalCycle).where(AppraisalCycle.org_code == org, AppraisalCycle.status.notin_(('Draft', 'Closed')),
                                      AppraisalCycle.goal_lock_date.is_not(None), AppraisalCycle.goal_lock_date <= day)
         .order_by(AppraisalCycle.goal_lock_date))
    return db.scalars(q).first()


def locked_cycle(db: Session, cycle_id: int, day: dt.date) -> AppraisalCycle | None:
    """The cycle of a template at a campus (v19: one row per cycle) when its lock date has come and it is not Closed."""
    c = db.get(AppraisalCycle, cycle_id)
    ok = c is not None and c.status not in ('Draft', 'Closed') and c.goal_lock_date is not None and c.goal_lock_date <= day
    return c if ok else None


def reason(c: AppraisalCycle) -> str:
    return (f'Từ ngày khóa điều chỉnh mục tiêu {c.goal_lock_date:%d/%m/%Y} của {c.cycle_code} ({c.org_code}) tới khi chu kỳ '
            'Closed, bản đang dùng của campus không đổi: không Apply, không gửi duyệt, không duyệt (BR-39.6)')
