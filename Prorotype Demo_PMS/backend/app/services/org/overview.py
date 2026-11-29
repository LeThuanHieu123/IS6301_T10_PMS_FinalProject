"""7.1 overview: group → HQ → campus → department with the number of people (PM-01, Q-16).

Everyone sees the whole group, including an account without any role (DR-32). No person is named here.
Counts are Active people only, like the org chart (BR-30.1). "Show details" (DR-01) is offered only where the user may
open the org chart by person, i.e. inside his PM-02 scope.
"""
from collections import defaultdict

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.context import Actor
from app.core.permissions import Granted
from app.data.org_tables import Department, Employee, OrgUnit
from app.services.org.visibility import can_open_org

TYPE_ORDER = {'Company': 0, 'Head Office': 1, 'Campus': 2}


def overview(db: Session, actor: Actor, found: list[Granted]) -> list[dict]:
    units = sorted(db.scalars(select(OrgUnit)), key=lambda u: (TYPE_ORDER.get(u.org_type, 9), u.org_code))
    depts = {d.dept_code: d for d in db.scalars(select(Department))}
    present = defaultdict(lambda: defaultdict(int))           # org -> dept -> Active people (0 if only Inactive)
    q = select(Employee.org_code, Employee.dept_code, Employee.status, func.count()).group_by(
        Employee.org_code, Employee.dept_code, Employee.status)
    for org, dept, status, n in db.execute(q):
        present[org][dept] += n if status == 'Active' else 0  # BR-30.1: people who left are not counted
    own = {u.org_code: sum(present[u.org_code].values()) for u in units}
    children = defaultdict(list)
    for u in units:
        children[u.parent_org_code].append(u.org_code)

    def subtree(code: str) -> int:
        return own[code] + sum(subtree(c) for c in children[code])

    out = []
    for u in units:
        opens = bool(present[u.org_code]) and can_open_org(db, actor, u.org_code, found)     # DR-01 + PM-02
        out.append({
            'org_code': u.org_code, 'org_name': u.org_name, 'org_type': u.org_type, 'parent_org_code': u.parent_org_code,
            'city': u.city, 'active_count': own[u.org_code], 'subtree_active_count': subtree(u.org_code),
            'allowed_actions': ['show_details'] if opens else [],
            'departments': [{'dept_code': d, 'dept_name': depts[d].dept_name, 'active_count': n,
                             'allowed_actions': ['show_details'] if opens else []}
                            for d, n in sorted(present[u.org_code].items(), key=lambda kv: depts[kv[0]].dept_name)],
        })
    return out
