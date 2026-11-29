"""SP4 Employee views and submits goals (docx 4.6, BR-15).

- Opening the rubric of a KPI is recorded only when the employee himself opens it (L1 / HR opening it does not count);
  the Submit button turns on when every KPI has been opened (BR-15.1). After a re-apply only the changed KPIs must be
  opened again (decision 0020 B4).
- Submit: Assigned -> Goal Submitted (statuses.yaml submit_goal), until the Mid-Year close; late is allowed (the 28/02
  deadline and the hạn Submit lại only drive reminders, BR-15.2, BR-39.8). A stale page is refused (DR-05)."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import actions, clock, state_machine
from app.core.context import Actor
from app.core.errors import NotFound, RuleError
from app.data.goal_tables import GoalLine, GoalSheet
from app.services.goal import goal_actions

ENTITY = 'Goal Sheet'


def check_revision(gs: GoalSheet, rev: int | None) -> None:
    if rev != gs.revision:
        raise RuleError('DR-05', f'Goal sheet {gs.goal_sheet_id} vừa được đổi (lần đổi thứ {gs.revision}, bạn đang xem lần thứ {rev}), '
                                 'ví dụ vừa được áp lại theo bản template mới hoặc vừa đồng bộ số từ hệ thống ngoài. '
                                 'Tải lại trang để xem bản mới rồi làm lại (DR-05).')


def mark_viewed(db: Session, actor: Actor, gs: GoalSheet, kpi_code: str) -> bool:
    """True when the open counts (the employee himself, first time since the KPI was given or changed)."""
    line = db.scalar(select(GoalLine).where(GoalLine.goal_sheet_id == gs.goal_sheet_id, GoalLine.kpi_code == kpi_code))
    if line is None:
        raise NotFound(f'{gs.goal_sheet_id} không có KPI {kpi_code}')
    if actor.emp_code != gs.emp_code or line.rubric_viewed_at is not None:
        return False
    line.rubric_viewed_at = clock.now(db)
    db.flush()
    return True


def submit(db: Session, actor: Actor, gs: GoalSheet, rev: int | None) -> None:
    check_revision(gs, rev)
    actions.ensure(db, actor, goal_actions.SUBMIT, gs, goal_actions.relations(db, actor, gs))
    state_machine.transition(db, ENTITY, gs, gs.goal_sheet_id, 'submit_goal', actor, 'EMP')
    gs.goal_submitted_at, gs.goal_submitted_by = clock.now(db), actor.emp_code
    gs.revision += 1
    db.flush()
