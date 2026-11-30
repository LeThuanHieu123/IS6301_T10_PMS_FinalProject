"""Milestones of an Appraisal Cycle (Data_Dictionary, sheet Appraisal_Cycle C) and the lock date (BR-39.3).

Order check (brief INC-02, chỗ tự diễn giải): every milestone lies between start and end and comes no earlier than
the one before it, e.g. the goal deadline 28/02 is before the Mid-Year start 01/06. It checks the data, not a new rule.
"""
import datetime as dt

from sqlalchemy.orm import Session

from app.core.dates import goal_lock_date
from app.data.config_tables import AppraisalCycle, AppraisalPolicy
from app.services.cycle.stage import cycles_with_policy

ORDER = [   # (field, label) in time order
    ('start_date', 'Bắt đầu'), ('goal_deadline', 'Hạn nộp mục tiêu'), ('my_start_date', 'Ngày mở Mid-Year'),
    ('my_self_due', 'Hạn tự đánh giá Mid-Year'), ('my_l1_due', 'Hạn L1 đánh giá Mid-Year'), ('my_close_date', 'Ngày đóng Mid-Year'),
    ('ye_start_date', 'Ngày mở Year-End'), ('ye_self_due', 'Hạn tự đánh giá Year-End'), ('ye_l1_due', 'Hạn L1 đánh giá Year-End'),
    ('norm_start', 'Mở chuẩn hóa'), ('publish_start', 'Mở công bố'), ('end_date', 'Kết thúc'),
]
DATE_FIELDS = [f for f, _ in ORDER]
LABEL = {**dict(ORDER), 'cycle_name': 'Tên chu kỳ'}


def order_errors(d: dict) -> dict[str, str]:
    errors = {f: 'Ngày bắt buộc' for f in DATE_FIELDS if d.get(f) is None}
    if errors:
        return errors
    for (prev, prev_label), (cur, cur_label) in zip(ORDER, ORDER[1:], strict=False):
        if d[cur] < d[prev]:
            errors[cur] = f'{cur_label} không được trước {prev_label} ({d[prev]:%d/%m/%Y})'
    if d['end_date'] <= d['start_date']:
        errors['end_date'] = 'Kết thúc phải sau Bắt đầu'
    return errors


def shift_year(day: dt.date, years: int) -> dt.date:
    """Same day and month, `years` later (29/02 falls back to 28/02). Used by clone (BR-35.5: dates only)."""
    try:
        return day.replace(year=day.year + years)
    except ValueError:
        return day.replace(year=day.year + years, day=28)


def refresh_lock_date(c: AppraisalCycle, p: AppraisalPolicy) -> None:
    """Lock date = Mid-Year start - goal_lock_days of the fixed policy (BR-39.3); 01/06/2026 - 30 = 02/05/2026."""
    c.goal_lock_date = goal_lock_date(c.my_start_date, p.goal_lock_days)


def refresh_lock_dates(db: Session, p: AppraisalPolicy) -> None:
    """BR-35.6: the policy's lock days changed before goal assignment -> every cycle that fixed it follows."""
    for c in cycles_with_policy(db, p.policy_code):
        refresh_lock_date(c, p)
    db.flush()


def adjustment_warning(c: AppraisalCycle) -> str | None:
    """DR-02: lock date on or before the goal deadline -> no adjustment window after the deadline."""
    if c.goal_lock_date and c.goal_lock_date <= c.goal_deadline:
        return (f'Ngày khóa điều chỉnh {c.goal_lock_date:%d/%m/%Y} rơi vào hoặc trước hạn nộp mục tiêu '
                f'{c.goal_deadline:%d/%m/%Y}: chu kỳ không còn cửa sổ điều chỉnh sau hạn nộp (DR-02)')
    return None
