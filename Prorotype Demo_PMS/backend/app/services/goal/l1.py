"""L1 of a goal sheet (BR-29.2, BR-45): always the current Reports To while the goal sheet is not Published (the
Published one keeps the L1 of the publish day, DR-31). A goal sheet of a Closed cycle is history and stays as it is
(brief INC-05). When the L1 has left and nobody replaced him, his backup resource acts for him (BR-45)."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.data.org_tables import Employee
from app.services.org.people import backup_usable


def follow_reports_to(db: Session, emp: Employee) -> int:
    """HRMS changed the Reports To of emp: his goal sheets not yet Published, of cycles not Closed, follow (BR-29.2)."""
    q = (select(GoalSheet).join(AppraisalCycle, AppraisalCycle.id == GoalSheet.cycle_id)
         .where(GoalSheet.emp_code == emp.emp_code, GoalSheet.status != 'Published', AppraisalCycle.status != 'Closed'))
    n = 0
    for gs in db.scalars(q):
        if gs.l1_emp_code != emp.reports_to:
            gs.l1_emp_code = emp.reports_to
            n += 1
    db.flush()
    return n


def acting_l1(db: Session, gs: GoalSheet) -> str | None:
    """Who does the L1 work now: the L1, or his usable backup when the L1 has left (BR-45)."""
    l1 = db.get(Employee, gs.l1_emp_code) if gs.l1_emp_code else None
    if l1 is None:
        return None
    if l1.status == 'Active':
        return l1.emp_code
    return l1.backup_resource if backup_usable(db, l1.backup_resource) else None
