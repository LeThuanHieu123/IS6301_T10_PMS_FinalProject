"""7.1 tab Designation and department list: HRMS catalogue, read only (Q-11), except the PMS eligible flag that
only Corporate HR switches (PM-40). The flag only matters for the next goal assignment; goal sheets already assigned
keep their state (DR-19, tested in INC-5)."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import actions, audit
from app.core.context import Actor
from app.core.errors import NotFound
from app.data.org_tables import Department, Designation, Employee

SET_ELIGIBLE = actions.Action('set_pms_eligible', 'PM-40', 'U')


def departments(db: Session) -> list[dict]:
    return [{'dept_code': d.dept_code, 'dept_name': d.dept_name, 'used_at': d.used_at, 'status': d.status}
            for d in db.scalars(select(Department).order_by(Department.dept_name))]


def _row(db: Session, actor: Actor, d: Designation) -> dict:
    return {'designation_code': d.designation_code, 'name_en': d.name_en, 'name_vn': d.name_vn, 'dept_code': d.dept_code,
            'dept_name': db.get(Department, d.dept_code).dept_name, 'employee_category': d.employee_category,
            'pms_eligible': d.pms_eligible, 'allowed_actions': actions.allowed_actions(db, actor, [SET_ELIGIBLE], d, set())}


def designations(db: Session, actor: Actor) -> list[dict]:
    q = select(Designation).order_by(Designation.dept_code, Designation.designation_code)
    return [_row(db, actor, d) for d in db.scalars(q)]


def set_pms_eligible(db: Session, actor: Actor, code: str, value: str) -> dict:
    d = db.get(Designation, code)
    if d is None:
        raise NotFound('Không có chức danh này')
    g = actions.ensure(db, actor, SET_ELIGIBLE, d, set())                  # PM-40: Corporate HR only
    if d.pms_eligible != value:
        audit.log(db, entity='Designation', key=code, event='set_pms_eligible', actor=actor, actor_role=g.role,
                  from_status=d.pms_eligible, to_status=value)
        d.pms_eligible = value
        db.flush()
        if value == 'Y':                     # BR-13.1: its people now get goals where the campus already gave (decision 0022 B1)
            from app.services.goal import joiner
            for emp in db.scalars(select(Employee.emp_code).where(Employee.designation_code == code).order_by(Employee.emp_code)):
                joiner.on_new_person(db, emp, 'becomes_eligible')
    return _row(db, actor, d)
