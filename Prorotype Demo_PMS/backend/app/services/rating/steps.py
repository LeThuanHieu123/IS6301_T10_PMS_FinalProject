"""The steps of a review, the frame "Tiến trình Mid-Year / Year-End" of menus 6, 5 and 3 (CR-031, decision 0034 B0 - B2).
Written once here; the screen only draws what it gets. Each step: key, title, state, warn, chip, note, link.

States: done | current (the step waiting now) | upcoming | missed (closed without it: a side not submitted) | skipped (a
step the goal sheet never reaches: no normalization without an L1 rating, BR-44.3). `warn` marks a missing side (5B,
BR-34.2; no L1 rating, BR-44.3) or the flag "Mid-Year chưa hoàn tất" (BR-43.4) so the screen adds the warning sign.

- Mid-Year: Tự đánh giá → L1 đánh giá → Hoàn tất. "Hoàn tất" is done once Mid-Year is closed (the close day passed or the
  goal sheet moved on to MY Completed / Year-End): "Đã đóng 31/07/2026"; a side not submitted by then is missed.
- Year-End: Tự đánh giá → L1 đánh giá → Chuẩn hóa → Công bố. The states follow the status of the goal sheet (Status_Catalog
  order) and the flags; dates are the person's own due date, the reminder date of the L1 and the latest date of the policy.
  Who normalizes = the role holding PM-33 (spec/permissions.yaml: Corporate HR only)."""
import datetime as dt

from app.core import clock
from app.core.visibility import YE_AFTER_L1, YE_AFTER_SELF
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet

WAITING = 'Đang chờ'
NORMALIZER = 'Corporate HR'                        # PM-33 Chuẩn hóa: CHR X/all (spec/permissions.yaml)
SKIPPED = 'Không vào chuẩn hóa'                    # BR-44.3
MY_CLOSED = ('MY Completed',) + YE_AFTER_SELF      # the goal sheet has left Mid-Year


def _d(day: dt.date) -> str:
    return f'{day:%d/%m/%Y}'


def _short(day: dt.date) -> str:
    return f'{day:%d/%m}'


def _sent(at: dt.datetime | None) -> str:
    """"Đã Submit 12/07/2026" (day of the Vietnam clock), or "Đã Submit" when the date is not shown to the reader."""
    return f'Đã Submit {_d(at.astimezone(clock.TZ).date())}' if at else 'Đã Submit'


def _step(key: str, title: str, state: str | None, note: str, chip: str | None = None, warn: bool = False,
          link: str | None = None) -> dict:
    return {'key': key, 'title': title, 'state': state, 'warn': warn, 'chip': chip, 'note': note, 'link': link}


def _settle(steps: list[dict]) -> list[dict]:
    """A step without a state yet: the first one waits now ("Đang chờ"), the others are not reached."""
    first = True
    for s in steps:
        if s['state'] is None:
            s['state'] = 'current' if first else 'upcoming'
            s['chip'] = WAITING if first else None
            first = False
    return steps


def mid_year(c: AppraisalCycle, gs: GoalSheet, day: dt.date) -> list[dict]:
    closed = day > c.my_close_date or gs.status in MY_CLOSED
    end = f'Đã đóng {_d(c.my_close_date)}' if closed else f'Đóng {_d(c.my_close_date)}'
    flag = closed and gs.my_incomplete == 'Y'

    def side(key: str, title: str, at: dt.datetime | None, due: dt.date) -> dict:
        if at:
            return _step(key, title, 'done', _sent(at))
        return _step(key, title, 'missed' if closed else None, f'Hạn nhắc {_short(due)}', 'Chưa Submit' if closed else None)

    return _settle([
        side('self', 'Tự đánh giá', gs.my_self_submitted_at, c.my_self_due),
        side('l1', 'L1 đánh giá', gs.my_l1_submitted_at, c.my_l1_due),
        _step('done', 'Hoàn tất', 'done' if closed else None, f'{end} · chưa hoàn tất' if flag else end, warn=flag),
    ])


def year_end(c: AppraisalCycle, gs: GoalSheet, due: dt.date, last: dt.date, self_at: dt.datetime | None,
             l1_at: dt.datetime | None) -> list[dict]:
    """`due` = the person's own self due date, `last` = latest date of the L1 (policy); `self_at` / `l1_at` = Submit times
    the reader may see (None hides the date: the employee sees nothing of the L1 before publish, BR-36.1)."""
    no_l1 = gs.status == 'YE Manager-Missing'
    published = gs.status == 'Published'
    if gs.self_missing == 'Y' or gs.status == 'YE Self-Missing':
        own = _step('self', 'Tự đánh giá', 'missed', f'Quá hạn {_d(due)} · tính 5B mọi KPI', 'Quá hạn', True)
    elif gs.status in YE_AFTER_SELF:
        own = _step('self', 'Tự đánh giá', 'done', _sent(self_at))
    else:
        own = _step('self', 'Tự đánh giá', None, f'Hạn {_short(due)}')
    if no_l1:
        l1 = _step('l1', 'L1 đánh giá', 'missed', f'Quá hạn tối đa {_d(last)}', 'Thiếu L1 rating', True)
    elif gs.status in YE_AFTER_L1:
        l1 = _step('l1', 'L1 đánh giá', 'done', _sent(l1_at))
    else:
        l1 = _step('l1', 'L1 đánh giá', None, f'Hạn nhắc {_short(c.ye_l1_due)}')
    if no_l1:
        norm = _step('norm', 'Chuẩn hóa', 'skipped', SKIPPED)
        out = _step('publish', 'Công bố', 'skipped', SKIPPED)
    elif published:
        norm = _step('norm', 'Chuẩn hóa', 'done', 'Đã chuẩn hóa')
        day = f' {_d(gs.published_date)}' if gs.published_date else ''
        out = _step('publish', 'Công bố', 'done', f'Đã công bố{day}', link='results')
    else:
        norm = _step('norm', 'Chuẩn hóa', None,
                     f'{NORMALIZER} đang chuẩn hóa' if gs.status in YE_AFTER_L1 else 'Sau L1 đánh giá')
        out = _step('publish', 'Công bố', None, 'Sau chuẩn hóa')
    return _settle([own, l1, norm, out])
