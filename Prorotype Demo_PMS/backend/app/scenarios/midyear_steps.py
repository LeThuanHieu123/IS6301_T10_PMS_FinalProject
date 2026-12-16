"""Steps of the INC-6 scenarios, each one a real service call as the right person (design 04 §6): numbers of the outside
systems (achievement_feed, the only direct write) then the sync, self ratings, L1 ratings, comments with their replies and
reactions, the Tổng kết tab of each side (CR-025). Sample numbers
come from services/rating/sample.py (fixed seed)."""
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import stamps
from app.data.goal_tables import GoalSheet
from app.data.seed import summary_text
from app.scenarios.inc4_campus import actor_of
from app.services.goal import build
from app.services.midyear import comment_files, comments, rater, rating, reactions, summary, sync
from app.services.midyear.sides import L1, SELF
from app.services.rating import progress, sample

YEAR_KEY = 'MY-2026'


def sheet(db: Session, emp_code: str, cycle_code: str = 'CYC-2026') -> GoalSheet:
    return db.scalar(select(GoalSheet).where(GoalSheet.emp_code == emp_code, GoalSheet.cycle_code == cycle_code))


def feed_all(db: Session, fixed: dict[tuple[str, str], Decimal] | None = None, cycle_code: str = 'CYC-2026') -> None:
    """The outside systems send a Mid-Year number for every Auto Rating KPI of the cycle, then Demo tools presses Đồng bộ."""
    fixed = fixed or {}
    for gs in db.scalars(select(GoalSheet).where(GoalSheet.cycle_code == cycle_code, GoalSheet.status != 'Exception')
                         .order_by(GoalSheet.goal_sheet_id)):
        for x in build.lines(db, gs):
            if x.auto_rating == 'Y':
                key = (gs.emp_code, x.kpi_code)
                value = fixed[key] if key in fixed else sample.rate(x, 'MY', f'{YEAR_KEY}-{gs.emp_code}-{x.kpi_code}')[0]
                sync.record(db, gs, x.kpi_code, 'MY', value)
    sync.run(db, 'MY')


def rate_self(db: Session, gs: GoalSheet, typed: dict[str, Decimal] | None = None, boxes: dict[str, str] | None = None) -> None:
    """The employee keeps the synced numbers, types the others (sample or `typed`), picks the suggested level, fills the
    five boxes of Tổng kết (`boxes`, the sample text for the rest: they are required for the Submit, decision 0031 B2),
    Submits."""
    typed = typed or {}
    rows = []
    for x in build.lines(db, gs):
        if x.kpi_code in typed:
            a = typed[x.kpi_code]
        elif x.auto_rating == 'Y' and x.my_self_achievement is not None:
            a = x.my_self_achievement
        else:
            a = sample.rate(x, 'MY', f'{YEAR_KEY}-{gs.emp_code}-{x.kpi_code}')[0]
        rows.append({'kpi_code': x.kpi_code, 'achievement': a, 'level': progress.evaluate(x, 'MY', a)['suggested']})
    me = actor_of(db, gs.emp_code)
    with stamps.acting(db, me):
        summary.save(db, me, gs, SELF, gs.revision, summary_text.boxes(gs.emp_code, 'Employee', boxes))
        rating.submit(db, me, gs, SELF, gs.revision, rows)


def rate_l1(db: Session, gs: GoalSheet, typed: dict[str, Decimal] | None = None,
            picks: dict[str, tuple[str, str]] | None = None, boxes: dict[str, str] | None = None) -> None:
    """The person rating now keeps or moves the prefilled number (sample), picks the suggestion, except `picks`
    {kpi: (level, nhận xét)} where he picks another level with a note (DR-18); `boxes` = the Tổng kết boxes he writes
    himself, the sample text for the rest (all five are required for the Submit, decision 0031 B2)."""
    typed, picks = typed or {}, picks or {}
    rows = []
    for x in build.lines(db, gs):
        if x.kpi_code in typed:
            a = typed[x.kpi_code]
        elif x.auto_rating == 'Y' and x.my_l1_achievement is not None:
            a = x.my_l1_achievement
        else:
            a = sample.near(x, 'MY', f'{YEAR_KEY}-{gs.emp_code}-{x.kpi_code}-L1', x.my_self_level)[0]
        level, note = picks.get(x.kpi_code, (progress.evaluate(x, 'MY', a)['suggested'], None))
        rows.append({'kpi_code': x.kpi_code, 'achievement': a, 'level': level, 'note': note})
    who, _ = rater.rater_of(db, gs)
    act = actor_of(db, who)
    with stamps.acting(db, act):
        summary.save(db, act, gs, L1, gs.revision, summary_text.boxes(gs.emp_code, 'L1', boxes))
        rating.submit(db, act, gs, L1, gs.revision, rows)


def comment(db: Session, emp_code: str, gs: GoalSheet, kpi_code: str | None, text: str,
            files: list[tuple[str, bytes]] | None = None) -> int:
    """Returns the id of the comment, so a reply or a reaction can follow. `files` = (name, bytes) sent with it (BR-16.7)."""
    who = actor_of(db, emp_code)
    with stamps.acting(db, who):
        sent = [comment_files.Upload(name, data) for name, data in files or []]
        return comments.add(db, who, gs, kpi_code, text, files=sent).feedback_id


def reply(db: Session, emp_code: str, gs: GoalSheet, parent_id: int, text: str) -> int:
    """A reply to a comment or to a reply, up to the 3rd tier (BR-16.5); the id of the new reply."""
    who = actor_of(db, emp_code)
    with stamps.acting(db, who):
        return comments.add(db, who, gs, None, text, parent_id).feedback_id


def react(db: Session, emp_code: str, gs: GoalSheet, comment_id: int, kind: str | None) -> None:
    """One reaction on a comment or reply, or taken back with None (BR-16.6)."""
    who = actor_of(db, emp_code)
    with stamps.acting(db, who):
        reactions.put(db, who, gs, comments.get(db, comment_id), kind)
