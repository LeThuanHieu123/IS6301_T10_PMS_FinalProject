"""Who rates a goal sheet now (brief INC-06 "Người đánh giá"; BR-29.2, BR-45.2, BR-45.4, BR-45.7; decision 0004).

- The L1 = current Reports To of the employee while he is Active (a new L1 after an HRMS change takes over, BR-29.4).
- The L1 left (Inactive) and nobody replaced him yet: his backup resource acts, if usable (Active with an Active account,
  decision 0004) and not the employee himself (BR-45.4); label "Làm thay cho <L1 cũ>" (BR-45.2).
- No usable backup: nobody rates (D1 shows "chưa có người đánh giá", BR-45.5, INC-9).
Same people as core/scope.py scope team (team_heads), so the menu 5 list and the rights agree."""
from sqlalchemy.orm import Session

from app.data.goal_tables import GoalSheet
from app.data.org_tables import Employee
from app.services.org.people import backup_usable, display_name


def rater_of(db: Session, gs: GoalSheet) -> tuple[str | None, str | None]:
    """(emp_code rating now, emp_code of the L1 he acts for when he is a backup)."""
    emp = db.get(Employee, gs.emp_code)
    l1 = db.get(Employee, emp.reports_to) if emp and emp.reports_to else None
    if l1 is None:
        return None, None
    if l1.status == 'Active':
        return l1.emp_code, None
    b = l1.backup_resource
    if b and b != gs.emp_code and backup_usable(db, b):
        return b, l1.emp_code
    return None, l1.emp_code


def acting_for(db: Session, gs: GoalSheet, emp_code: str | None) -> str | None:
    """The L1 that emp_code acts for on this goal sheet (None when he is the L1 himself)."""
    who, gone = rater_of(db, gs)
    return gone if who == emp_code and gone else None


def rater_view(db: Session, gs: GoalSheet) -> dict | None:
    who, gone = rater_of(db, gs)
    if who is None:
        return None
    return {'emp_code': who, 'full_name': display_name(db, who),
            'acting_for': None if gone is None else {'emp_code': gone, 'full_name': display_name(db, gone)}}
