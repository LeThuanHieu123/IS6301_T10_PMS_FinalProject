"""Steps of the INC-7a scenarios, each one a real service call as the right person (design 04 §6): Year-End numbers of the
outside systems (achievement_feed, the only direct write) then the Year-End sync, Year-End self ratings, a draft, the
extensions of menu 3. Levels come from the plan of scenarios/yearend_l1_steps.py (INC-7b: a person of sheet Calibration_Pool
gets exactly his score once his L1 rates; others sample levels, fixed seed, key YE-2026); numbers from services/rating/sample.py."""
import datetime as dt
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import stamps
from app.data.goal_tables import GoalSheet
from app.scenarios import yearend_l1_steps as l1_steps
from app.scenarios.inc4_campus import actor_of
from app.services.goal import build
from app.services.midyear import sync
from app.services.rating import sample
from app.services.yearend import extend, rating

YEAR_KEY = 'YE-2026'


def feed_all(db: Session, fixed: dict[tuple[str, str], Decimal] | None = None, cycle_code: str = 'CYC-2026') -> None:
    """The outside systems send a Year-End number for every Auto Rating KPI of the cycle, then Demo tools presses Đồng bộ Year-End."""
    fixed = fixed or {}
    for gs in db.scalars(select(GoalSheet).where(GoalSheet.cycle_code == cycle_code, GoalSheet.status == 'MY Completed')
                         .order_by(GoalSheet.goal_sheet_id)):
        levels, _ = l1_steps.plan(db, gs)
        for x in build.lines(db, gs):
            if x.auto_rating == 'Y':
                key = (gs.emp_code, x.kpi_code)
                value = fixed[key] if key in fixed else sample.value_for(x, 'YE', levels[x.kpi_code])
                sync.record(db, gs, x.kpi_code, 'YE', value)
    sync.run(db, 'YE')


def rows_for(db: Session, gs: GoalSheet, typed: dict[str, Decimal] | None = None) -> list[dict]:
    """Every KPI: `typed` with its suggested level, else the planned level with the synced or sample number."""
    return l1_steps.self_rows(db, gs, typed)


def rate_self(db: Session, gs: GoalSheet, typed: dict[str, Decimal] | None = None, boxes: dict[str, str] | None = None) -> None:
    """The employee keeps the synced numbers, types the others, picks the suggested level, fills the five nhận xét tổng kết
    (`boxes`, the sample text for the rest: required for the Submit, BR-47.5), Submits."""
    me = actor_of(db, gs.emp_code)
    with stamps.acting(db, me):
        l1_steps.fill_summary(db, me, gs, 'Employee', boxes)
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
