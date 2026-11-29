"""Comment Mid-Year (BR-16, docx 4.7, 4.8; brief INC-06 AC-4): on one KPI or for the whole goal sheet (kpi_code
empty), between the employee, the person rating, Campus HR and Corporate HR within their scope (PM-20). No Yes / No,
no limit of turns, the status never changes (BR-16.2). Written while the cycle is in stage Mid-Year; read only from
Year-End (BR-16.4, window.comment_block). No edit, no delete (the talk stays as it was, brief INC-06).

Who is told (MY_COMMENT_NEW, decision 0026 B2 "người trong cuộc"): the employee and the person rating now always; a
Campus HR / Corporate HR only after he has commented on this goal sheet himself; never the writer."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import actions, clock
from app.core.context import Actor
from app.core.errors import RuleError
from app.data.feedback_tables import Feedback
from app.data.goal_tables import GoalSheet
from app.services.goal import build
from app.services.midyear import my_actions, rater
from app.services.notify.send import notify
from app.services.org.people import display_name

PHASE = 'MY'
MAX_LEN = 1000
HR_ROLES = ('Campus HR', 'Corporate HR')


def of_sheet(db: Session, gs: GoalSheet) -> list[Feedback]:
    q = (select(Feedback).where(Feedback.goal_sheet_id == gs.goal_sheet_id, Feedback.phase == PHASE)
         .order_by(Feedback.created_at, Feedback.feedback_id))
    return list(db.scalars(q))


def add(db: Session, actor: Actor, gs: GoalSheet, kpi_code: str | None, content: str) -> Feedback:
    g = actions.ensure(db, actor, my_actions.COMMENT, gs, my_actions.relations(db, actor, gs))
    text = (content or '').strip()
    if not text:
        raise RuleError('VALIDATION', 'Nhập nội dung comment', {'content': 'Nhập nội dung comment'})
    if len(text) > MAX_LEN:
        raise RuleError('VALIDATION', f'Comment tối đa {MAX_LEN} chữ', {'content': f'Tối đa {MAX_LEN} chữ'})
    if kpi_code and kpi_code not in {x.kpi_code for x in build.lines(db, gs)}:
        raise RuleError('VALIDATION', f'{gs.goal_sheet_id} không có KPI {kpi_code}')
    acting = rater.acting_for(db, gs, actor.emp_code) if g.role == 'L1' else None
    row = Feedback(goal_sheet_id=gs.goal_sheet_id, kpi_code=kpi_code or None, phase=PHASE, from_emp_code=actor.emp_code,
                   from_role=my_actions.ROLE_NAME[g.role], on_behalf_of=acting, content=text, created_at=clock.now(db))
    db.add(row)
    db.flush()
    _tell(db, gs, row)
    return row


def participants(db: Session, gs: GoalSheet) -> list[str]:
    """Employee, the person rating now, and every HR who has commented on this goal sheet (decision 0026 B2)."""
    who, _ = rater.rater_of(db, gs)
    hr = [f.from_emp_code for f in of_sheet(db, gs) if f.from_role in HR_ROLES]
    return list(dict.fromkeys([gs.emp_code, *([who] if who else []), *hr]))


def _tell(db: Session, gs: GoalSheet, row: Feedback) -> None:
    to = [p for p in participants(db, gs) if p != row.from_emp_code]
    for emp in to:
        link = (f'/my-review?cycle={gs.cycle_code}' if emp == gs.emp_code else
                f'/team-review/{gs.goal_sheet_id}' if emp == rater.rater_of(db, gs)[0] else
                f'/goal-setting/{gs.goal_sheet_id}?tab=mid-year')
        notify(db, 'MY_COMMENT_NEW', [emp], {'người viết': display_name(db, row.from_emp_code),
                                             'nhân viên': display_name(db, gs.emp_code)}, link)
