"""How goal sheets use a template (Data_Dictionary Template.has_submitted_goal: computed; BR-38.7, BR-38.8).

- has_submitted_goal: a goal sheet of the template, in any cycle, has been submitted: it has a submit time, it is past
  Goal Submitted (Mid-Year on: the system may have submitted it, BR-43.6), or its History has a Submit (a goal sheet
  submitted and then re-applied is Assigned again, but it was submitted: decision 0021 B1). The 2025 goal sheets count
  too, so a Revoked template that was used in 2025 cannot be deleted (history, TS-24.2).
- delete_note: what deleting a Revoked template nobody submitted does to its goal sheets (decision 0021 B1), for the
  confirm box. Example: TPL-008 given to 8 people of C01 on 15/01, revoked on 20/01 -> 8 goal sheets go to Exception."""
from sqlalchemy import exists, func, or_, select
from sqlalchemy.orm import Session

from app.data.goal_tables import GoalSheet
from app.data.system_tables import AuditLog

NOT_SUBMITTED = ('Exception', 'Assigned')


def has_submitted_goal(db: Session, template_code: str) -> bool:
    submitted_once = select(AuditLog.entity_key).where(AuditLog.entity == 'Goal Sheet', AuditLog.event == 'submit_goal')
    q = select(GoalSheet.goal_sheet_id).where(GoalSheet.template_code == template_code,
                                             or_(GoalSheet.goal_submitted_at.is_not(None), GoalSheet.status.notin_(NOT_SUBMITTED),
                                                 GoalSheet.goal_sheet_id.in_(submitted_once)))
    return bool(db.scalar(select(exists(q))))


def given_count(db: Session, template_code: str) -> int:
    """Goal sheets given from the template that are still Assigned."""
    q = select(func.count()).select_from(GoalSheet).where(GoalSheet.template_code == template_code, GoalSheet.status == 'Assigned')
    return db.scalar(q) or 0


def delete_note(db: Session, template_code: str) -> str | None:
    n = given_count(db, template_code)
    if not n:
        return None
    return (f'{n} goal sheet đang Assigned (chưa ai Submit) được giao từ {template_code} sẽ về Exception "chưa có template" '
            'và Corporate HR được báo; có template dùng được thì Campus HR bấm Apply ở menu 3 lần nữa (decision 0021 B1).')
