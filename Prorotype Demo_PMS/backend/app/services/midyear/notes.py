"""Nhận xét of a side on a KPI at Mid-Year (DR-18, DR-22 made like Year-End): required when the side picks a level
other than its own suggestion; plain text up to 1.000 letters (decision 0026 B3). Stored as Feedback MY-SELF / MY-L1,
one row per KPI per side, rewritten while the side is a draft (physical_overrides enum_values). Year-End (INC-7) uses the
same rows with phase YE-SELF / YE-L1."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import clock
from app.core.context import Actor
from app.data.feedback_tables import Feedback
from app.data.goal_tables import GoalSheet

PHASE = {'Employee': 'MY-SELF', 'L1': 'MY-L1'}
SUFFIX = {'Employee': 'SELF', 'L1': 'L1'}
ROLE = {'Employee': 'Employee', 'L1': 'L1 Manager'}
MAX_LEN = 1000


def code(side: str, phase: str = 'MY') -> str:
    return f'{phase}-{SUFFIX[side]}'


def of_sheet(db: Session, gs: GoalSheet, side: str, phase: str = 'MY') -> dict[str, Feedback]:
    q = select(Feedback).where(Feedback.goal_sheet_id == gs.goal_sheet_id, Feedback.phase == code(side, phase))
    return {f.kpi_code: f for f in db.scalars(q)}


def put(db: Session, actor: Actor, gs: GoalSheet, side: str, kpi_code: str, text: str | None, acting_for: str | None,
        phase: str = 'MY') -> None:
    """Write (or remove, when empty) the note of one KPI; the writer and time follow the last save."""
    row = of_sheet(db, gs, side, phase).get(kpi_code)
    text = (text or '').strip()
    if not text:
        if row is not None:
            db.delete(row)
        return
    now = clock.now(db)                                   # before the new row exists (clock reads the DB)
    if row is None:
        db.add(Feedback(goal_sheet_id=gs.goal_sheet_id, kpi_code=kpi_code, phase=code(side, phase), content=text,
                        from_emp_code=actor.emp_code, from_role=ROLE[side], on_behalf_of=acting_for, created_at=now))
    elif row.content != text:
        row.content, row.from_emp_code, row.from_role, row.on_behalf_of, row.created_at = text, actor.emp_code, ROLE[side], acting_for, now
