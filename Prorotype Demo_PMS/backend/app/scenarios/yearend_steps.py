"""Steps of the INC-7a scenarios, each one a real service call as the right person (design 04 §6): Year-End numbers of the
outside systems (achievement_feed, the only direct write) then the Year-End sync, Year-End self ratings, a draft, the
extensions of menu 3. Sample numbers come from services/rating/sample.py (fixed seed, key YE-2026)."""
import datetime as dt
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import stamps
from app.data.goal_tables import GoalSheet
from app.scenarios.inc4_campus import actor_of
from app.services.goal import build
from app.services.midyear import summary, sync
from app.services.rating import progress, sample
from app.services.yearend import extend, rating
from app.services.yearend.sides import SELF

YEAR_KEY = 'YE-2026'


def feed_all(db: Session, fixed: dict[tuple[str, str], Decimal] | None = None) -> None:
    """The outside systems send a Year-End number for every Auto Rating KPI of 2026, then Demo tools presses Đồng bộ Year-End."""
    fixed = fixed or {}
    for gs in db.scalars(select(GoalSheet).where(GoalSheet.cycle_code == 'CYC-2026', GoalSheet.status == 'MY Completed')
                         .order_by(GoalSheet.goal_sheet_id)):
        for x in build.lines(db, gs):
            if x.auto_rating == 'Y':
                value = fixed.get((gs.emp_code, x.kpi_code)) or sample.rate(x, 'YE', f'{YEAR_KEY}-{gs.emp_code}-{x.kpi_code}')[0]
                sync.record(db, gs, x.kpi_code, 'YE', value)
    sync.run(db, 'YE')


def rows_for(db: Session, gs: GoalSheet, typed: dict[str, Decimal] | None = None) -> list[dict]:
    """Every KPI: the synced number of an Automation KPI, else `typed` or a sample number; the suggested level."""
    typed, rows = typed or {}, []
    for x in build.lines(db, gs):
        if x.kpi_code in typed:
            a = typed[x.kpi_code]
        elif x.auto_rating == 'Y' and x.ye_self_achievement is not None:
            a = x.ye_self_achievement
        else:
            a = sample.rate(x, 'YE', f'{YEAR_KEY}-{gs.emp_code}-{x.kpi_code}')[0]
        rows.append({'kpi_code': x.kpi_code, 'achievement': a, 'level': progress.evaluate(x, 'YE', a)['suggested']})
    return rows


def rate_self(db: Session, gs: GoalSheet, typed: dict[str, Decimal] | None = None, boxes: dict[str, str] | None = None) -> None:
    """The employee keeps the synced numbers, types the others, picks the suggested level, fills Tổng kết (`boxes`), Submits."""
    me = actor_of(db, gs.emp_code)
    with stamps.acting(db, me):
        if boxes:
            summary.save(db, me, gs, SELF, gs.revision, boxes)
        rating.submit(db, me, gs, gs.revision, rows_for(db, gs, typed))


def save_draft(db: Session, gs: GoalSheet, rows: list[dict]) -> None:
    me = actor_of(db, gs.emp_code)
    with stamps.acting(db, me):
        rating.save(db, me, gs, gs.revision, rows)


def extend_as(db: Session, emp_code: str, gs: GoalSheet, due: dt.date, reason: str) -> None:
    """Gia hạn tự đánh giá at menu 3 by a Campus HR, or by a Corporate HR on a goal sheet of a Campus HR (PM-23)."""
    who = actor_of(db, emp_code)
    with stamps.acting(db, who):
        extend.extend(db, who, gs, gs.revision, due.isoformat(), reason)
