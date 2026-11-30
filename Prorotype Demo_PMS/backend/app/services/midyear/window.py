"""When each Mid-Year step is open for one goal sheet (brief INC-06 "Đợt Mid-Year"). Dates come from the cycle (8.2);
the system blocks only on the days written in the BR (DR-21): the Mid-Year close (31/07) and the start of Year-End (01/10).

- Self rating: cycle in stage Mid-Year (from 01/06), goal sheet Goal Submitted, until the end of the close date; 20/06 is
  only a reminder date (BR-43.1).
- L1 rating: after the employee submitted (MY Self-Rated, BR-43.2), until the end of the close date; 15/07 = reminder.
- Comment: while the cycle is in stage Mid-Year (01/06 .. 30/09), on any goal sheet with goals; from Year-End (01/10)
  read only (BR-16.4). The cycle stage job (INC-2) moves the stage, so no lock job is needed."""
import datetime as dt

from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet

BEFORE = ('Draft', 'Active')
OPEN = 'Mid-Year'


def _d(d: dt.date) -> str:
    return f'{d:%d/%m/%Y}'


def _stage_block(c: AppraisalCycle, gs: GoalSheet, day: dt.date) -> tuple[str, str] | None:
    if gs.status == 'Exception':
        return 'TR', 'Goal sheet Exception chưa có mục tiêu: không có Mid-Year'
    if c.status in BEFORE:
        return 'BR-43.1', f'Mid-Year mở từ {_d(c.my_start_date)}'
    if c.status != OPEN or day > c.my_close_date:
        return 'BR-43.3', f'Mid-Year đã đóng ngày {_d(c.my_close_date)}: rating Mid-Year đã khóa'
    return None


def self_block(c: AppraisalCycle, gs: GoalSheet, day: dt.date) -> tuple[str, str] | None:
    blocked = _stage_block(c, gs, day)
    if blocked:
        return blocked
    if gs.status == 'Assigned':
        return 'TR', 'Nộp mục tiêu ở menu 3 trước khi tự đánh giá Mid-Year'
    if gs.status != 'Goal Submitted':
        return 'TR', 'Đã Submit tự đánh giá Mid-Year: phần tự đánh giá đã khóa'
    return None


def l1_block(c: AppraisalCycle, gs: GoalSheet, day: dt.date) -> tuple[str, str] | None:
    blocked = _stage_block(c, gs, day)
    if blocked:
        return blocked
    if gs.status in ('Assigned', 'Goal Submitted'):
        return 'BR-43.2', 'Chờ nhân viên Submit tự đánh giá Mid-Year (BR-43.2)'
    if gs.status != 'MY Self-Rated':
        return 'TR', 'Đã Submit rating Mid-Year: phần L1 đánh giá đã khóa'
    return None


def comment_block(c: AppraisalCycle, gs: GoalSheet) -> tuple[str, str] | None:
    if gs.status == 'Exception':
        return 'TR', 'Goal sheet Exception chưa có mục tiêu: không có comment Mid-Year'
    if c.status in BEFORE:
        return 'BR-16.4', f'Comment Mid-Year mở từ {_d(c.my_start_date)}'
    if c.status != OPEN:
        return 'BR-16.4', f'Comment Mid-Year đã khóa từ {_d(c.ye_start_date)} (mở Year-End): chỉ xem'
    return None


def dates(c: AppraisalCycle) -> dict:
    return {'start': c.my_start_date.isoformat(), 'self_due': c.my_self_due.isoformat(), 'l1_due': c.my_l1_due.isoformat(),
            'close': c.my_close_date.isoformat(), 'comments_until': (c.ye_start_date - dt.timedelta(days=1)).isoformat()}


def notice(c: AppraisalCycle, gs: GoalSheet, day: dt.date) -> tuple[str, str]:
    """The one line above the Mid-Year block (brief INC-06 screen 4) as (kind, words). The kind is for the screen, so it
    never has to recognise a line by its words: exception / not_open / goal_first / deadlines / closed."""
    if gs.status == 'Exception':
        return 'exception', 'Goal sheet Exception chưa có mục tiêu: không có Mid-Year'
    if c.status in BEFORE:
        return 'not_open', f'Mid-Year mở từ {_d(c.my_start_date)}'
    if c.status == OPEN and day <= c.my_close_date:
        if gs.status == 'Assigned':
            return 'goal_first', f'Nộp mục tiêu ở menu 3 trước khi tự đánh giá Mid-Year (được tới hết {_d(c.my_close_date)})'
        return 'deadlines', (f'Hạn tự đánh giá {_d(c.my_self_due)}, hạn L1 đánh giá {_d(c.my_l1_due)} (hạn để nhắc); '
                             f'Submit được tới hết {_d(c.my_close_date)}')
    if c.status == OPEN:
        return 'closed', f'Mid-Year đã đóng ngày {_d(c.my_close_date)} · Comment mở tới hết {_d(c.ye_start_date - dt.timedelta(days=1))}'
    return 'closed', f'Mid-Year đã đóng ngày {_d(c.my_close_date)} · Comment đã khóa từ {_d(c.ye_start_date)}'
