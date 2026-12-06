"""Technical stops of menu 8.3 (decision 0008, Q2; brief INC-1 AC-13). They do not change any PMS flow; they keep at
least one Corporate HR able to open 8.3. Every stop returns (code, message) or None, like an actions.Guard.

(a) Corporate HR does not lock his own account and does not drop his own CHR role;
(b) the CHR role of the last Active Corporate HR (account Active, employee Active) is not dropped;
(c) Campus HR is only given to an employee of a campus (Org Unit type Campus).
CR-010 (DR-46): Campus HR also manages the accounts of his campus, but not the accounts of Corporate HR and senior staff,
never gives the Corporate HR role, and does not edit his own roles.
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import scope
from app.core.context import Actor
from app.data.access_tables import Role, UserAccount, UserAccountRole
from app.data.org_tables import Employee, OrgUnit

CODE = 'DEC-0008'
DR46 = 'DR-46'
SENIOR = {'DES-CEO', 'DES-DACA', 'DES-HRD', 'DES-FC', 'DES-PRIN', 'DES-VP'}   # CEO, Director, Finance Controller, Principal, VP


def relations(db: Session, actor: Actor, acc: UserAccount) -> set[str]:
    """What the account's employee is to the actor (scope: Campus HR only reaches his campus)."""
    return scope.relations_to_employee(db, actor, db.get(Employee, acc.emp_code))


def self_block(actor: Actor, acc: UserAccount, what: str) -> tuple[str, str] | None:
    """(a)"""
    if acc.emp_code == actor.emp_code:
        return CODE, f'Không tự {what} của chính mình (để luôn còn tài khoản quản lý được 8.3)'
    return None


def has_chr(db: Session, username: str) -> bool:
    return db.scalar(select(UserAccountRole.username).join(Role, Role.role_code == UserAccountRole.role_code)
                     .where(UserAccountRole.username == username, Role.short == 'CHR')) is not None


def last_chr_block(db: Session, acc: UserAccount) -> tuple[str, str] | None:
    """(b) acc holds CHR and no other Active Corporate HR is left."""
    q = (select(UserAccount.username).join(UserAccountRole, UserAccountRole.username == UserAccount.username)
         .join(Role, Role.role_code == UserAccountRole.role_code).join(Employee, Employee.emp_code == UserAccount.emp_code)
         .where(Role.short == 'CHR', UserAccount.status == 'Active', Employee.status == 'Active',
                UserAccount.username != acc.username))
    if has_chr(db, acc.username) and db.scalar(q.limit(1)) is None:
        return CODE, 'Đây là Corporate HR cuối cùng còn Active: không bỏ role Corporate HR được'
    return None


def cahr_block(db: Session, emp_code: str) -> tuple[str, str] | None:
    """(c)"""
    emp = db.get(Employee, emp_code)
    if db.get(OrgUnit, emp.org_code).org_type != 'Campus':
        return CODE, 'Campus HR chỉ gán cho nhân viên thuộc một campus'
    return None


def remove_chr_block(db: Session, actor: Actor, acc: UserAccount) -> tuple[str, str] | None:
    """(a) + (b) for dropping the CHR role of acc."""
    return self_block(actor, acc, 'bỏ role Corporate HR') or last_chr_block(db, acc)


def campus_hr_block(db: Session, role: str, acc: UserAccount) -> tuple[str, str] | None:
    """DR-46: acting as Campus HR, the account of a Corporate HR or of senior staff is left to Corporate HR."""
    if role != 'CAHR':
        return None
    if has_chr(db, acc.username):
        return DR46, 'Tài khoản Corporate HR: chỉ Corporate HR khóa, mở khóa, sửa role'
    if db.get(Employee, acc.emp_code).designation_code in SENIOR:
        return DR46, 'Nhân sự cấp cao: chỉ Corporate HR khóa, mở khóa, sửa role'
    return None
