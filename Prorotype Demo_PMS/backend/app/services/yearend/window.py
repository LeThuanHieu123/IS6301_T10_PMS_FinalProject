"""When the Year-End self rating of one goal sheet is open (brief INC-07 "INC-7a"; BR-34.1, BR-43.5, DR-21, DR-30).

- Open while the cycle is in stage Year-End (from its Year-End start, CYC-2026: 01/10), the goal sheet is MY Completed (the
  flag "Mid-Year chưa hoàn tất" never blocks, BR-43.5), until the end of the person's due date: the extended date
  (self_due_date) or else the date of the cycle (ye_self_due, 31/10). These are the days the system blocks on (DR-21).
- An extension may reach at most self_ext_max_days working days (Mon - Fri, core/dates.py) after the date of the cycle
  (POL-2026: 5, so 06/11/2026), counted from 31/10 whatever the number of extensions (DR-30)."""
import datetime as dt

from sqlalchemy.orm import Session

from app.core.dates import add_working_days
from app.core.status_label import label
from app.core.visibility import YE_AFTER_SELF
from app.data.config_tables import AppraisalCycle, AppraisalPolicy
from app.data.goal_tables import GoalSheet
from app.services.org.people import display_name

OPEN = 'Year-End'
BEFORE = ('Draft', 'Active', 'Mid-Year')


def d(day: dt.date) -> str:
    return f'{day:%d/%m/%Y}'


def due(c: AppraisalCycle, gs: GoalSheet) -> dt.date:
    return gs.self_due_date or c.ye_self_due


def policy(db: Session, c: AppraisalCycle) -> AppraisalPolicy | None:
    return db.get(AppraisalPolicy, c.policy_code) if c.policy_code else None


def last_due(db: Session, c: AppraisalCycle) -> dt.date:
    p = policy(db, c)
    return add_working_days(c.ye_self_due, p.self_ext_max_days if p else 0)


def working_days(start: dt.date, end: dt.date) -> int:
    """Working days after `start` up to `end` (Mon - Fri): 31/10/2026 → 06/11/2026 = 5."""
    return sum(1 for i in range(1, (end - start).days + 1) if (start + dt.timedelta(days=i)).weekday() < 5)


def self_block(c: AppraisalCycle, gs: GoalSheet, day: dt.date) -> tuple[str, str] | None:
    if gs.status == 'Exception':
        return 'TR', 'Goal sheet Exception chưa có mục tiêu: không có Year-End'
    if c.status in BEFORE:
        return 'BR-34.1', f'Tự đánh giá Year-End mở từ {d(c.ye_start_date)}'
    if gs.status == 'YE Self-Missing':
        return 'BR-34.2', f'Hết hạn tự đánh giá {d(due(c, gs))} mà chưa Submit: phần tự đánh giá tính 5B và đã khóa'
    if gs.status in YE_AFTER_SELF:
        return 'TR', 'Đã Submit tự đánh giá Year-End: phần tự đánh giá đã khóa'
    if gs.status != 'MY Completed':
        return 'TR', f'Goal sheet đang {label(gs.status)}: chưa tự đánh giá Year-End được'
    if c.status != OPEN or day > due(c, gs):
        return 'BR-34.1', f'Đã qua hạn tự đánh giá Year-End {d(due(c, gs))}: phần tự đánh giá đã khóa'
    return None


def dates(c: AppraisalCycle, gs: GoalSheet) -> dict:
    """Same keys as the Mid-Year dates (the page reuses its parts): Submit is possible until the person's due date."""
    end = due(c, gs).isoformat()
    return {'start': c.ye_start_date.isoformat(), 'self_due': end, 'l1_due': c.ye_l1_due.isoformat(), 'close': end,
            'comments_until': end}


def info(db: Session, c: AppraisalCycle, gs: GoalSheet) -> dict:
    """The `ye` part of the block: due dates, the extension, the weights of the score (PM-10, BR-33.1), the 5B flag."""
    p, mine = policy(db, c), due(c, gs)
    return {'self_due': mine.isoformat(), 'base_due': c.ye_self_due.isoformat(), 'last_due': last_due(db, c).isoformat(),
            'extended': gs.self_due_date is not None and gs.self_due_date != c.ye_self_due,
            'ext_reason': gs.self_ext_reason, 'ext_by': display_name(db, gs.self_ext_by) if gs.self_ext_by else None,
            'ext_days_used': working_days(c.ye_self_due, mine) if mine > c.ye_self_due else 0,
            'ext_days_max': p.self_ext_max_days if p else 0,
            'self_weight': float(p.self_weight) if p else None, 'l1_weight': float(p.l1_weight) if p else None,
            'self_missing': gs.self_missing == 'Y'}


def notice(c: AppraisalCycle, gs: GoalSheet, day: dt.date) -> tuple[str, str]:
    """The line above the Year-End block as (kind, words): exception / not_open / deadlines / missing / closed."""
    if gs.status == 'Exception':
        return 'exception', 'Goal sheet Exception chưa có mục tiêu: không có Year-End'
    if c.status in BEFORE:
        return 'not_open', f'Tự đánh giá Year-End mở từ {d(c.ye_start_date)}'
    if gs.status == 'YE Self-Missing':
        return 'missing', f'Hết hạn tự đánh giá {d(due(c, gs))} mà chưa Submit: phần tự đánh giá tính 5B (BR-34.2)'
    if c.status == OPEN and day <= due(c, gs):
        extra = f' (đã gia hạn từ {d(c.ye_self_due)})' if due(c, gs) != c.ye_self_due else ''
        return 'deadlines', f'Hạn tự đánh giá Year-End {d(due(c, gs))}{extra}; L1 đánh giá trước {d(c.ye_l1_due)}'
    if gs.status in YE_AFTER_SELF:
        return 'closed', f'Đã Submit tự đánh giá Year-End · L1 đánh giá trước {d(c.ye_l1_due)}'
    return 'closed', f'Tự đánh giá Year-End đã đóng ngày {d(due(c, gs))}'
