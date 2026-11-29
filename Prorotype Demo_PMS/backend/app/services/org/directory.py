"""7.2 Employee Directory rows and the 7.1 person panel. Data from HRMS, read only (Q-11).

- Rows follow the PM-02 scope; L1 / Employee never see people who left, even when asking for them (DR-37).
- Category is the designation's category, never typed (BR-31.1).
- The panel (7.1) has: code, name, unit, department, designation, Reports To (= L1, BR-29.1), backup (BR-45.1), status.
  E-mail, functional manager and category are only in 7.2 (design 03 §2).
- Account data (has_account, account_status, filter has_account) belongs to 8.3 (PM-03, Corporate HR only), so 7.2
  rows carry it only for Corporate HR (BUG after reviewer CR008_1, finding 7; used by the 8.3 create-account dialog).
"""
from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from app.core.context import Actor
from app.core.errors import Forbidden, NotFound
from app.core.permissions import Granted, grants
from app.data.access_tables import UserAccount
from app.data.org_tables import Department, Designation, Employee, OrgUnit
from app.services.org import people
from app.services.org.visibility import employee_condition, ensure_employee, ensure_org, sees_inactive


def _base(db: Session, e: Employee, d: Designation) -> dict:
    return {'emp_code': e.emp_code, 'full_name': e.full_name, 'org_code': e.org_code,
            'org_name': db.get(OrgUnit, e.org_code).org_name, 'dept_code': e.dept_code,
            'dept_name': db.get(Department, e.dept_code).dept_name, 'designation_code': d.designation_code,
            'designation': d.name_en, 'reports_to': people.upline_of(db, e),            # BR-29.1, BR-30.1
            'backup': people.backup_of(db, e), 'status': e.status}                      # BR-45.1


def panel(db: Session, actor: Actor, found: list[Granted], emp_code: str) -> dict:
    emp = db.get(Employee, emp_code)
    if emp is None:
        raise NotFound('Không có nhân viên này')
    ensure_employee(db, actor, emp, found)                                              # PM-02, DR-37
    return _base(db, emp, db.get(Designation, emp.designation_code))


def rows(db: Session, actor: Actor, found: list[Granted], *, org: str | None = None, dept: str | None = None,
         designation: str | None = None, category: str | None = None, status: str = 'Active',
         has_account: bool | None = None) -> dict:
    sees_accounts = bool(grants(actor, 'PM-03', 'R'))                                  # 8.3: Corporate HR only
    if has_account is not None and not sees_accounts:
        raise Forbidden('PM-03', 'Lọc theo tài khoản chỉ dành cho Corporate HR (8.3 Access Management)')
    if org:
        ensure_org(db, actor, org, found)                                                 # PM-02: other campus = 403
    q = (select(Employee, Designation).join(Designation, Designation.designation_code == Employee.designation_code)
         .where(employee_condition(db, actor, found)).order_by(Employee.emp_code))      # DR-37 inside the condition
    if status in ('Active', 'Inactive'):
        q = q.where(Employee.status == status)
    has = exists().where(UserAccount.emp_code == Employee.emp_code)
    for cond, on in ((Employee.org_code == org, org), (Employee.dept_code == dept, dept),
                     (Employee.designation_code == designation, designation),
                     (Designation.employee_category == category, category),
                     (has if has_account else ~has, has_account is not None)):
        if on:
            q = q.where(cond)
    hr_view = sees_inactive(found)                                                      # DR-38: Corporate HR / Campus HR
    out = []
    for e, d in db.execute(q):
        acc = db.scalar(select(UserAccount).where(UserAccount.emp_code == e.emp_code)) if sees_accounts else None
        upline = people.upline_named(db, e) if hr_view else people.upline_of(db, e)
        out.append({**_base(db, e, d), 'reports_to': upline, 'work_email': e.work_email, 'category': d.employee_category,    # BR-31.1
                    'functional_manager': people.person_ref(db, e.functional_manager), 'team': e.team,
                    **({'has_account': acc is not None, 'account_status': acc.status if acc else None} if sees_accounts else {})})
    return {'rows': out, 'can_see_inactive': hr_view}
