"""The lines of the deadline bar that are not deadlines (CR-031, decision 0034 B0, B3): the screen writes the dates of the
phase (frontend lib/review.ts deadlineLines), then these lines, each with its kind:
- open   = when something opens or stays open ("Mid-Year mở từ 01/06/2026", "Comment mở tới hết 30/09/2026");
- lock   = what is already closed (shown with a lock icon): "Mid-Year đã đóng ngày 31/07/2026: đánh giá đã khóa";
- action = what the reader must do first, or why there is nothing to rate (goal first, goal sheet Exception): the bar turns
  amber (tone warning).
The progress lines of the old banner (submitted, waiting for normalization, 5B, no L1 rating) are not here: the steps say
them (services/rating/steps.py). The words come from services/midyear/window.py and services/yearend/window.py."""
import datetime as dt

from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.services.midyear import window as my
from app.services.yearend import window as ye


def _line(text: str, kind: str) -> dict:
    return {'text': text, 'kind': kind}


def tone(lines: list[dict]) -> str:
    return 'warning' if any(x['kind'] == 'action' for x in lines) else 'info'


def mid_year(c: AppraisalCycle, gs: GoalSheet, day: dt.date) -> list[dict]:
    kind, words = my.notice(c, gs, day)
    if kind in ('exception', 'goal_first'):
        return [_line(words, 'action')]
    if kind == 'not_open':
        return [_line(words, 'open')]
    if kind != 'closed':
        return []                                                  # deadlines: the dates already say it
    out = [_line(f'Mid-Year đã đóng ngày {ye.d(c.my_close_date)}: đánh giá đã khóa', 'lock')]
    if c.status == my.OPEN:                                        # comments stay open until Year-End starts (BR-16.4)
        return out + [_line(f'Comment mở tới hết {ye.d(c.ye_start_date - dt.timedelta(days=1))}', 'open')]
    return out + [_line(f'Comment đã khóa từ {ye.d(c.ye_start_date)} (mở Year-End): chỉ xem', 'lock')]


def year_end(c: AppraisalCycle, gs: GoalSheet, day: dt.date, last: dt.date) -> list[dict]:
    if gs.status == 'Exception':
        return [_line(ye.notice(c, gs, day)[1], 'action')]
    if c.status in ye.BEFORE:
        return [_line(f'Tự đánh giá Year-End mở từ {ye.d(c.ye_start_date)}', 'open')]
    out = []
    due = ye.due(c, gs)
    if c.status != ye.OPEN or day > due:
        out.append(_line(f'Tự đánh giá Year-End đã đóng ngày {ye.d(due)}', 'lock'))
    if day > last:
        out.append(_line(f'Đánh giá Year-End của L1 đã đóng sau {ye.d(last)}', 'lock'))
    return out
