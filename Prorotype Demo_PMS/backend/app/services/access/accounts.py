"""Accounts of menu 8.3 (PM-03): list, create, manual roles and campus phụ trách.
- Corporate HR: every account. Campus HR (CR-010, DR-46): accounts of his campus, only the Campus HR role, not the
  accounts of Corporate HR and senior staff; the scope comes from the PM-03 grant (core/scope).

- Only Corporate HR and Campus HR are assigned by hand; L1 and Employee are derived by the system (design 04 §3,
  docx 3.6), so the list shows both the manual roles and the roles the user really has now.
- Campus phụ trách only exists for Corporate HR and only splits the work; it never limits rights (BR-12.1).
- A new account: employee still Active (BR-30.2) and without an account; username = work e-mail (as the seed).
"""
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core import actions, rich_text, scope, stamps, state_machine
from app.core.context import Actor
from app.core.errors import NotFound, RuleError
from app.core.permissions import Granted
from app.core.roles import roles_of
from app.data.access_tables import Role, UserAccount, UserAccountCampus, UserAccountRole
from app.data.org_tables import Designation, Employee
from app.services.access import guards
from app.services.access.lock import ACCOUNT_ACTIONS, ASSIGN_CAHR, ASSIGN_CHR, CREATE, EDIT_ROLES, REMOVE_CHR

MANUAL = ('CHR', 'CAHR')


def get(db: Session, username: str) -> UserAccount:
    acc = db.get(UserAccount, username)
    if acc is None:
        raise NotFound('Không có tài khoản này')
    return acc


def row(db: Session, actor: Actor, acc: UserAccount) -> dict:
    emp = db.get(Employee, acc.emp_code)
    manual = sorted(db.scalars(select(Role.short).join(UserAccountRole, UserAccountRole.role_code == Role.role_code)
                               .where(UserAccountRole.username == acc.username)))
    campuses = sorted(db.scalars(select(UserAccountCampus.org_code).where(UserAccountCampus.username == acc.username)))
    rel = scope.relations_to_employee(db, actor, emp)
    _, why = actions.evaluate(db, actor, EDIT_ROLES, acc, rel)
    return {'username': acc.username, 'emp_code': emp.emp_code, 'full_name': emp.full_name, 'org_code': emp.org_code,
            'designation': db.get(Designation, emp.designation_code).name_en, 'employee_status': emp.status,
            'status': acc.status, 'manual_roles': manual, 'roles': sorted(roles_of(db, acc)), 'campuses': campuses,
            'allowed_actions': actions.allowed_actions(db, actor, ACCOUNT_ACTIONS, acc, rel),
            'protected': why[1] if why and why[0] == guards.DR46 else None,     # DR-46: shown instead of the buttons
            'note': acc.note, **stamps.out(db, acc)}


def list_accounts(db: Session, found: list[Granted]) -> list[dict]:
    actor = found[0].actor
    q = (select(UserAccount).join(Employee, Employee.emp_code == UserAccount.emp_code)
         .where(scope.employee_filter_any(db, actor, [g.grant.scope for g in found])).order_by(Employee.org_code, Employee.emp_code))
    return [row(db, actor, a) for a in db.scalars(q)]


def _set_roles(db: Session, username: str, manual_roles: list[str], campuses: list[str]) -> None:
    codes = {short: code for short, code in db.execute(select(Role.short, Role.role_code))}
    db.execute(delete(UserAccountRole).where(UserAccountRole.username == username))
    db.execute(delete(UserAccountCampus).where(UserAccountCampus.username == username))
    for short in sorted(set(manual_roles)):
        db.add(UserAccountRole(username=username, role_code=codes[short]))
    for org in sorted(set(campuses)):
        db.add(UserAccountCampus(username=username, org_code=org))
    db.flush()


def _note(note: str | None) -> str | None:
    """Ghi chú có định dạng, không bắt buộc, tối đa 500 chữ (CR-015 mục 4)."""
    if (msg := rich_text.error(note, 500, 'Ghi chú')):
        raise RuleError('PM-03', 'Chưa lưu được tài khoản: ' + msg, {'note': msg})
    return rich_text.clean(note)


def create(db: Session, actor: Actor, emp_code: str, manual_roles: list[str], campuses: list[str], note: str | None = None) -> dict:
    emp = db.get(Employee, emp_code)
    if emp is None:
        raise NotFound('Không có nhân viên này')
    acc = UserAccount(username=emp.work_email.lower(), emp_code=emp_code, status=None, note=_note(note))
    rel = scope.relations_to_employee(db, actor, emp)
    g = actions.ensure(db, actor, CREATE, acc, rel)                               # PM-03 C (Campus HR: his campus)
    if emp.status != 'Active':                                                    # BR-30.2
        raise RuleError('BR-30.2', 'Nhân viên đã nghỉ việc (HRMS: Inactive): không tạo tài khoản')
    if db.scalar(select(UserAccount).where(UserAccount.emp_code == emp_code)) is not None:
        raise RuleError('BR-30.2', 'Nhân viên này đã có tài khoản (mỗi nhân viên một tài khoản)')
    if 'CHR' in manual_roles or campuses:
        actions.ensure(db, actor, ASSIGN_CHR, acc, rel)                           # DR-46
    if 'CAHR' in manual_roles:
        actions.ensure(db, actor, ASSIGN_CAHR, acc, rel)                          # decision 0008 (c)
        if (blocked := guards.campus_hr_block(db, g.role, acc)):                  # DR-46: no manual role for senior staff
            raise RuleError(*blocked)
    state_machine.transition(db, 'User Account', acc, acc.username, 'create_account', actor, g.role)
    db.add(acc)
    db.flush()
    _set_roles(db, acc.username, manual_roles, campuses)
    from app.services.goal import joiner  # INC-5: a person who joined mid-cycle gets goals now (BR-13.2)
    joiner.on_new_person(db, emp_code, 'create_account')
    return row(db, actor, acc)


def update_roles(db: Session, actor: Actor, username: str, manual_roles: list[str], campuses: list[str], note: str | None = None) -> dict:
    acc = get(db, username)
    rel = guards.relations(db, actor, acc)
    actions.ensure(db, actor, EDIT_ROLES, acc, rel)                                # PM-03 U, DR-46
    if guards.has_chr(db, username) and 'CHR' not in manual_roles:
        actions.ensure(db, actor, REMOVE_CHR, acc, rel)                            # decision 0008 (a), (b)
    if 'CHR' in manual_roles or campuses:
        actions.ensure(db, actor, ASSIGN_CHR, acc, rel)                            # DR-46
    if 'CAHR' in manual_roles:
        actions.ensure(db, actor, ASSIGN_CAHR, acc, rel)                           # decision 0008 (c)
    acc.note = _note(note)
    _set_roles(db, username, manual_roles, campuses)
    stamps.touch(db, acc)                    # roles live in child rows: the save still counts as a change
    return row(db, actor, acc)
