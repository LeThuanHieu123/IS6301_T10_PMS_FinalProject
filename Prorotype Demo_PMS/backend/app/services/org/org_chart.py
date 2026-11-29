"""Organization chart of one department of one Org Unit ("Show details", DR-01), or of a whole Org Unit
(docx 3.4 / 3.5 draw a whole campus). Drawn by Reports To; the department is only a field on the card (docx 3.4).

- Only Active people are drawn (BR-30.1).
- An L1 who left (Inactive) and still has Active people below becomes a vacant box
  "Vị trí trống · Backup đang làm thay: <tên>"; his direct reports stay under the box until HRMS sets a new L1 (BR-30.1).
  The box does not name the person who left.
- A person whose L1 is outside the chart is a root with one line "Báo cáo cho: …".
- `direct_report_count` counts the boxes right below a box on the whole-group chart (Active people and vacant boxes,
  BR-30.1), so it does not shrink when only one department is drawn (CR-002 card).
- Scope: PM-02 (Corporate HR every campus, others their own Org Unit), checked before anything is read.
"""
from collections import defaultdict

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.context import Actor
from app.core.errors import NotFound
from app.core.permissions import Granted
from app.data.org_tables import Department, Designation, Employee, OrgUnit
from app.services.org import people
from app.services.org.visibility import ensure_org


def _has_active_below(code: str, children_of: dict, seen: set) -> bool:
    for c in children_of[code]:
        if c.emp_code in seen:
            continue
        seen.add(c.emp_code)
        if c.status == 'Active' or _has_active_below(c.emp_code, children_of, seen):
            return True
    return False


def _on_chart(e: Employee, children_of: dict) -> bool:
    """Drawn on an org chart: Active, or a leaver who still has Active people below (vacant box, BR-30.1)."""
    return e.status == 'Active' or _has_active_below(e.emp_code, children_of, set())


def chart(db: Session, actor: Actor, found: list[Granted], org: str, dept: str | None) -> dict:
    unit = db.get(OrgUnit, org)
    department = db.get(Department, dept) if dept else None
    if unit is None or (dept and department is None):
        raise NotFound('Không có đơn vị / department này')
    ensure_org(db, actor, org, found)                                              # PM-02
    everyone = list(db.scalars(select(Employee).order_by(Employee.emp_code)))
    children_of = defaultdict(list)
    for e in everyone:
        children_of[e.reports_to].append(e)
    titles = {d.designation_code: d.name_en for d in db.scalars(select(Designation))}
    dept_names = {d.dept_code: d.dept_name for d in db.scalars(select(Department))}
    in_chart = [e for e in everyone if e.org_code == org and (dept is None or e.dept_code == dept)]
    shown = [e for e in in_chart if _on_chart(e, children_of)]                    # BR-30.1

    nodes, vacancies = {}, 0
    for e in shown:
        node = {'kind': 'person', 'emp_code': e.emp_code, 'full_name': e.full_name, 'label': None, 'backup': None,
                'designation': titles[e.designation_code], 'dept_name': dept_names[e.dept_code], 'upline': None,
                'direct_report_count': sum(_on_chart(c, children_of) for c in children_of[e.emp_code]), 'children': []}
        if e.status != 'Active':                                                  # BR-30.1: vacant position
            vacancies += 1
            node.update(kind='vacancy', emp_code=None, full_name=None, label=people.vacancy_label(db, e),
                        backup=people.backup_of(db, e))                           # BR-45.1
        node['key'] = node['emp_code'] or f'vacancy-{vacancies}'
        nodes[e.emp_code] = node
    roots = []
    for e in shown:
        parent = nodes.get(e.reports_to)
        if parent is not None:
            parent['children'].append(nodes[e.emp_code])
        else:
            nodes[e.emp_code]['upline'] = people.upline_text(db, e)
            roots.append(nodes[e.emp_code])
    return {'org_code': unit.org_code, 'org_name': unit.org_name, 'dept_code': dept,
            'dept_name': department.dept_name if department else None, 'roots': roots}
