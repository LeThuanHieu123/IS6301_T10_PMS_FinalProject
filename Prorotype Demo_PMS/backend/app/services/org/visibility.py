"""Which employee records a user may see (PM-02; Q-11, Q-16, Q-24 decided 10/11/2026; decision 0008).

- The grants are the user's PM-02 read grants (permissions.require('PM-02', 'R') in the API).
- Scope 'all' (Corporate HR) = every campus (BR-12.1). Scope 'campus' = the viewer's unit along the Org Unit tree
  (core.scope.org_subtree, BR-12): people at HQ (group office) see HQ and every campus; people at a campus see it.
- A grant whose condition says 'chỉ người Active' (L1, Employee) never shows people who left (DR-37).
- A grant whose condition says 'cộng direct report' (L1) adds the team: direct reports, incl. the team of an Inactive
  L1 he backs up (BR-45; core.scope 'team', Active only). The team adds rows in 7.2 and panels, not whole org charts:
  opening another unit's chart would show all of that unit.
- An account without any role has no PM-02 grant: it only gets the 7.1 overview (DR-32), handled by the API returning 403.
"""
from sqlalchemy import and_, exists, false, or_, select
from sqlalchemy.orm import Session

from app.core import scope
from app.core.context import Actor
from app.core.errors import Forbidden
from app.core.permissions import Granted
from app.data.org_tables import Employee

ACTIVE_ONLY = 'chỉ người Active'          # condition text of the L1 / EMP cells of PM-02 (spec/permissions.yaml)
PLUS_TEAM = 'cộng direct report'          # condition text of the L1 cell of PM-02 (decision 0008)


def can_open_org(db: Session, actor: Actor, org_code: str, found: list[Granted]) -> bool:
    """PM-02 scope on one Org Unit: 'all' opens every unit (BR-12.1), 'campus' the viewer's unit and the units below."""
    if any(g.grant.scope == 'all' for g in found):
        return True
    return any(g.grant.scope == 'campus' for g in found) and org_code in scope.org_subtree(db, actor.org_code)


def ensure_org(db: Session, actor: Actor, org_code: str, found: list[Granted]) -> None:
    if not can_open_org(db, actor, org_code, found):
        raise Forbidden('PM-02', 'Đơn vị này ngoài phạm vi dữ liệu của bạn')


def sees_inactive(found: list[Granted]) -> bool:
    """DR-37: Corporate HR and Campus HR also see people who left (7.2); L1 and Employee do not."""
    return any(ACTIVE_ONLY not in g.grant.condition for g in found)


def employee_condition(db: Session, actor: Actor, found: list[Granted]):
    """OR of the user's PM-02 grants (a user with several roles sees the union of their rows)."""
    parts = []
    for g in found:
        cond = scope.employee_filter(db, actor, g.grant.scope)
        if PLUS_TEAM in g.grant.condition:
            cond = or_(cond, scope.employee_filter(db, actor, 'team'))          # decision 0008, BR-45
        if ACTIVE_ONLY in g.grant.condition:
            cond = and_(cond, Employee.status == 'Active')                      # DR-37
        parts.append(cond)
    return or_(*parts) if parts else false()


def ensure_employee(db: Session, actor: Actor, emp: Employee, found: list[Granted]) -> None:
    visible = db.scalar(select(exists().where(Employee.emp_code == emp.emp_code, employee_condition(db, actor, found))))
    if not visible:
        raise Forbidden('PM-02', 'Nhân viên này ngoài phạm vi dữ liệu của bạn')
