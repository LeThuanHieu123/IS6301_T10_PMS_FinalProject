"""Apply one change received from the HRMS mock (Demo tools). HRMS is an external system, so these are direct writes
(design 04 §6); every change is logged as "nguồn: HRMS (giả lập)" in hrms_change.

Effects inside PMS:
- status -> Inactive: the System locks the user account (BR-30.3); the person leaves the org chart (BR-30.1).
- status -> Active again: the account stays Locked until Corporate HR unlocks it in 8.3 (Q-12).
- Reports To change: the org chart and the L1 follow at once (BR-29.1), so do the goal sheets not yet Published (BR-29.2).
- New profile: after the first Apply of the campus and until 31/07 the person gets a goal sheet once he also has an
  account (BR-13.2, services/goal/joiner.py).
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import clock
from app.core.errors import NotFound, RuleError
from app.data.org_tables import Employee
from app.data.system_tables import HrmsChange
from app.services.access.lock import lock_for_inactive
from app.services.goal import joiner, l1

SOURCE = 'HRMS (giả lập)'


def _log(db: Session, changeset: str, emp_code: str, field: str, old, new) -> dict:
    db.add(HrmsChange(changeset=changeset, emp_code=emp_code, field=field, old_value=old, new_value=new,
                      biz_date=clock.today(db), biz_at=clock.now(db)))
    return {'emp_code': emp_code, 'field': field, 'old_value': old, 'new_value': new}


def employee(db: Session, emp_code: str) -> Employee:
    emp = db.get(Employee, emp_code)
    if emp is None:
        raise NotFound(f'HRMS không có nhân viên {emp_code}')
    return emp


def set_status(db: Session, changeset: str, emp: Employee, status: str, out: dict) -> None:
    if emp.status == status:
        return
    out['changes'].append(_log(db, changeset, emp.emp_code, 'status', emp.status, status))
    emp.status = status
    db.flush()
    if status == 'Inactive':
        out['locked_accounts'] += lock_for_inactive(db, emp.emp_code)          # BR-30.3


def set_reports_to(db: Session, changeset: str, emp: Employee, boss_code: str | None, out: dict) -> None:
    if boss_code:
        boss = employee(db, boss_code)
        walk = boss
        while walk is not None:                                               # data integrity: no Reports To loop
            if walk.emp_code == emp.emp_code:
                raise RuleError('DEMO', f'Reports To {boss_code} tạo vòng lặp quản lý với {emp.emp_code}')
            walk = db.get(Employee, walk.reports_to) if walk.reports_to else None
        if boss.status != 'Active':
            raise RuleError('DEMO', f'{boss_code} đã nghỉ việc, không làm Reports To mới được')
    if emp.reports_to == (boss_code or None):
        return
    out['changes'].append(_log(db, changeset, emp.emp_code, 'reports_to', emp.reports_to, boss_code or None))
    emp.reports_to = boss_code or None
    db.flush()
    l1.follow_reports_to(db, emp)                                             # BR-29.2: goal sheets follow the new L1


def add_employee(db: Session, changeset: str, profile: dict, out: dict) -> Employee:
    """A new profile sent by HRMS from its onboarding module (decision 0004: PMS does not cover onboarding)."""
    emp = Employee(**profile)
    db.add(emp)
    db.flush()
    out['changes'].append(_log(db, changeset, emp.emp_code, 'created', None, f'{emp.full_name} · {emp.designation_code}'))
    joiner.on_new_person(db, emp.emp_code, 'hrms_new_employee')               # BR-13.2 (needs an account: usually none yet)
    return emp


def recent(db: Session, limit: int = 50) -> list[dict]:
    q = select(HrmsChange).order_by(HrmsChange.id.desc()).limit(limit)
    return [{'id': c.id, 'changeset': c.changeset, 'emp_code': c.emp_code, 'field': c.field, 'old_value': c.old_value,
             'new_value': c.new_value, 'biz_date': c.biz_date.isoformat(), 'source': SOURCE} for c in db.scalars(q)]


def new_result() -> dict:
    return {'changes': [], 'locked_accounts': []}


def form_change(db: Session, emp_code: str, status: str | None, reports_to: str | None) -> dict:
    """The small form of Demo tools: change Status and / or Reports To of one employee."""
    out = new_result()
    emp = employee(db, emp_code)
    if reports_to is not None:
        set_reports_to(db, 'form', emp, reports_to, out)
    if status:
        set_status(db, 'form', emp, status, out)
    return out
