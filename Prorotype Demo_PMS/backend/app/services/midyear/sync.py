"""Outside-system numbers for KPIs with Auto Rating On (BR-18.1, PM-29; design 04 §6). Demo tools writes the numbers
into achievement_feed (the LMS, CRM, helpdesk… of the real system); this sync copies the latest number of each
(goal sheet, KPI, phase) into the boxes of the goal line. Runs only from the "Đồng bộ" button (Mid-Year; the daily
Year-End job comes with INC-7), never when a page is opened.

A box is written only while its side may still change it: the employee box until the self rating is submitted and while
the employee has not typed his own number; the L1 box the same with the L1 side (flags my_*_ach_edited). A goal sheet
that got a new number counts as changed (revision + 1), so a page opened before the sync cannot save its old numbers
back and wipe the outside system's number (DR-05; review G4.6 F1)."""
import datetime as dt
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import clock
from app.data.goal_tables import GoalLine, GoalSheet
from app.data.library_tables import Kpi
from app.data.system_tables import AchievementFeed

SELF_OPEN = ('Assigned', 'Goal Submitted')
L1_OPEN = ('Assigned', 'Goal Submitted', 'MY Self-Rated')


def record(db: Session, gs: GoalSheet, kpi_code: str, phase: str, value: Decimal) -> AchievementFeed:
    kpi = db.get(Kpi, kpi_code)
    row = AchievementFeed(goal_sheet_id=gs.goal_sheet_id, kpi_code=kpi_code, phase=phase, value=value,
                          source=(kpi.data_source if kpi and kpi.data_source else 'Hệ thống ngoài'), recorded_at=clock.now(db))
    db.add(row)
    db.flush()
    return row


def _latest(db: Session, phase: str) -> dict[tuple[str, str], AchievementFeed]:
    out: dict[tuple[str, str], AchievementFeed] = {}
    for f in db.scalars(select(AchievementFeed).where(AchievementFeed.phase == phase).order_by(AchievementFeed.recorded_at, AchievementFeed.id)):
        out[(f.goal_sheet_id, f.kpi_code)] = f
    return out


def run(db: Session, phase: str = 'MY') -> dict[str, int]:
    """Returns {'self': boxes written on the employee side, 'l1': on the L1 side}."""
    if phase != 'MY':
        raise ValueError('Đồng bộ Year-End làm ở INC-7')
    written = {'self': 0, 'l1': 0}
    changed: set[str] = set()
    now: dt.datetime = clock.now(db)
    for (gs_id, kpi_code), f in _latest(db, phase).items():
        gs = db.get(GoalSheet, gs_id)
        line = db.scalar(select(GoalLine).where(GoalLine.goal_sheet_id == gs_id, GoalLine.kpi_code == kpi_code))
        if gs is None or line is None or line.auto_rating != 'Y':
            continue
        if gs.status in SELF_OPEN and line.my_self_ach_edited != 'Y' and line.my_self_achievement != f.value:
            line.my_self_achievement = f.value
            written['self'] += 1
            changed.add(gs_id)
        if gs.status in L1_OPEN and line.my_l1_ach_edited != 'Y' and line.my_l1_achievement != f.value:
            line.my_l1_achievement = f.value
            written['l1'] += 1
            changed.add(gs_id)
        f.synced_at = now
    for gs_id in changed:                # a page opened before the sync is now stale: its save is refused (DR-05, G4.6 F1)
        db.get(GoalSheet, gs_id).revision += 1
    db.flush()
    return written
