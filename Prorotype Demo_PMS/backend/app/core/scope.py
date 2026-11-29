"""Row scope per entity (design 04 §4). Employee part (P3 / INC-1); goal sheet part (INC-5, Q-14, BR-36.9) at the end.

campus = the viewer's Org Unit and every unit below it in the Org Unit tree (docx 3.2; decision 0008):
HQ is the group office, so a person at HQ covers HQ and the 5 campuses; a person at a campus covers that campus.

team = Active direct reports (Reports To = me), plus Active direct reports of an Inactive L1 whose backup resource I am
(BR-45), never my own record (BR-45.4). Inactive people are out of the team (decision 0004: goal sheet of a person who
left is out of scope); the directory (7.2) still lists them through the campus / all scopes."""
from sqlalchemy import false, or_, select, true
from sqlalchemy.orm import Session

from app.core.context import Actor
from app.core.roles import campus_hr_codes, team_leads_via_backup
from app.data.goal_tables import GoalSheet
from app.data.org_tables import Employee, OrgUnit


def org_subtree(db: Session, org_code: str | None) -> set[str]:
    """org_code and every Org Unit below it (docx 3.2: a role held at a unit sees that unit and all its children)."""
    if not org_code:
        return set()
    children: dict[str | None, list[str]] = {}
    for code, parent in db.execute(select(OrgUnit.org_code, OrgUnit.parent_org_code)):
        children.setdefault(parent, []).append(code)
    out, todo = set(), [org_code]
    while todo:
        code = todo.pop()
        if code not in out:
            out.add(code)
            todo += children.get(code, [])
    return out


def team_heads(db: Session, actor: Actor) -> list[str]:
    """L1 heads whose direct reports the actor may act on: himself, plus Inactive L1s he backs up (BR-45)."""
    return [actor.emp_code, *team_leads_via_backup(db, actor.emp_code)]


def employee_filter(db: Session, actor: Actor, scope: str):
    """SQLAlchemy condition on Employee for one scope."""
    if scope == 'all':
        return true()
    if scope == 'campus':
        return Employee.org_code.in_(org_subtree(db, actor.org_code))
    if scope == 'team':
        return Employee.reports_to.in_(team_heads(db, actor)) & (Employee.emp_code != actor.emp_code) & (Employee.status == 'Active')
    if scope == 'self':
        return Employee.emp_code == actor.emp_code
    raise ValueError(f'Unknown scope {scope}')


def employee_filter_any(db: Session, actor: Actor, scopes: list[str]):
    """OR of several scopes (a user with several roles sees the union of their rows; G3 finding 3)."""
    if not scopes:
        return false()
    return or_(*[employee_filter(db, actor, s) for s in sorted(set(scopes))])


def relations_to_employee(db: Session, actor: Actor, emp: Employee) -> set[str]:
    """What `emp` is to the actor: 'self', 'team' (direct report incl. backup case), 'campus' (same org unit)."""
    rel = set()
    if emp.emp_code == actor.emp_code:
        rel.add('self')
    elif emp.reports_to in team_heads(db, actor) and emp.status == 'Active':
        rel.add('team')
    if emp.org_code in org_subtree(db, actor.org_code):
        rel.add('campus')
    return rel


def employees(db: Session, actor: Actor, scopes: list[str]):
    return select(Employee).where(employee_filter_any(db, actor, scopes))


# Goal sheets (design 04 §4; BR-36.9, DR-29, DR-40): campus = goal sheets of the campus pool EXCEPT goal sheets of a
# Campus HR (another one of the same campus, and his own: that one he only opens as Employee, scope self); Corporate HR
# does all HR work on them. team = goal sheets of the Active direct reports (and of a backed-up L1, BR-45), never mine.

def goal_sheet_filter(db: Session, actor: Actor, scope: str):
    if scope == 'all':
        return true()
    if scope == 'campus':
        return GoalSheet.calibration_pool.in_(org_subtree(db, actor.org_code)) & GoalSheet.emp_code.notin_(campus_hr_codes(db))
    if scope == 'team':
        return GoalSheet.emp_code.in_(select(Employee.emp_code).where(employee_filter(db, actor, 'team')))
    if scope == 'self':
        return GoalSheet.emp_code == actor.emp_code
    raise ValueError(f'Unknown scope {scope}')


def goal_sheet_filter_any(db: Session, actor: Actor, scopes: list[str]):
    if not scopes:
        return false()
    return or_(*[goal_sheet_filter(db, actor, s) for s in sorted(set(scopes))])


def relations_to_goal_sheet(db: Session, actor: Actor, emp_code: str, pool: str) -> set[str]:
    """What a goal sheet (of emp_code, in campus pool) is to the actor: 'self', 'team', 'campus' (not a Campus HR's)."""
    rel = set()
    if emp_code == actor.emp_code:
        return {'self'}
    emp = db.get(Employee, emp_code)
    if emp is not None and emp.status == 'Active' and emp.reports_to in team_heads(db, actor):
        rel.add('team')
    if pool in org_subtree(db, actor.org_code) and emp_code not in campus_hr_codes(db):
        rel.add('campus')
    return rel
