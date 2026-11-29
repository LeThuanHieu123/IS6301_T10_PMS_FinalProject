"""Lock / unlock a User Account (menu 8.3) and the automatic lock when HRMS marks an employee Inactive.
Corporate HR acts on every account, Campus HR on the accounts of his campus except Corporate HR and senior staff (DR-46).

Status changes only through the state machine (spec/statuses.yaml, User Account):
  lock_account      Active -> Locked  by Corporate HR / Campus HR (PM-03)
  unlock_account    Locked -> Active  by Corporate HR / Campus HR, only while the employee is still Active (Q-12, BR-30.2)
  employee_inactive Active -> Locked  by the System when HRMS sets the employee Inactive (BR-30.3)
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import actions, state_machine
from app.core.context import SYSTEM, Actor
from app.data.access_tables import UserAccount
from app.data.org_tables import Employee
from app.services.access import guards

ENTITY = 'User Account'


def _can_lock(db: Session, actor: Actor, g, acc: UserAccount):
    if acc.status != 'Active':
        return 'TR', 'Tài khoản đang bị khóa'
    return guards.self_block(actor, acc, 'khóa tài khoản') or guards.campus_hr_block(db, g.role, acc)   # 0008 (a), DR-46


def _can_unlock(db: Session, actor: Actor, g, acc: UserAccount):
    if acc.status != 'Locked':
        return 'TR', 'Tài khoản đang mở'
    if (blocked := guards.campus_hr_block(db, g.role, acc)):                   # DR-46
        return blocked
    if db.get(Employee, acc.emp_code).status != 'Active':                       # Q-12, BR-30.2
        return 'BR-30.2', 'Nhân viên đã nghỉ việc (HRMS: Inactive): không mở khóa được'
    return None


def _can_remove_chr(db: Session, actor: Actor, g, acc: UserAccount):
    if not guards.has_chr(db, acc.username):
        return guards.CODE, 'Tài khoản này không có role Corporate HR'
    return guards.remove_chr_block(db, actor, acc)                              # decision 0008 (a), (b)


def _can_assign_cahr(db: Session, actor: Actor, g, acc: UserAccount):
    return guards.cahr_block(db, acc.emp_code)                                  # decision 0008 (c)


def _can_edit_roles(db: Session, actor: Actor, g, acc: UserAccount):
    if g.role == 'CAHR' and acc.emp_code == actor.emp_code:                     # DR-46: no own role change
        return guards.self_block(actor, acc, 'sửa role')
    return guards.campus_hr_block(db, g.role, acc)                              # DR-46


def _can_assign_chr(db: Session, actor: Actor, g, acc: UserAccount):
    return None if g.role == 'CHR' else (guards.DR46, 'Chỉ Corporate HR gán role Corporate HR và campus phụ trách')


CREATE = actions.Action('create', 'PM-03', 'C')
EDIT_ROLES = actions.Action('edit_roles', 'PM-03', 'U', _can_edit_roles)
LOCK = actions.Action('lock', 'PM-03', 'U', _can_lock)
UNLOCK = actions.Action('unlock', 'PM-03', 'U', _can_unlock)
REMOVE_CHR = actions.Action('remove_chr', 'PM-03', 'U', _can_remove_chr)       # the dialog may untick Corporate HR
ASSIGN_CAHR = actions.Action('assign_cahr', 'PM-03', 'U', _can_assign_cahr)    # the dialog may tick Campus HR
ASSIGN_CHR = actions.Action('assign_chr', 'PM-03', 'U', _can_assign_chr)       # the dialog may tick Corporate HR
ACCOUNT_ACTIONS = [EDIT_ROLES, LOCK, UNLOCK, REMOVE_CHR, ASSIGN_CAHR, ASSIGN_CHR]


def lock(db: Session, actor: Actor, acc: UserAccount) -> None:
    g = actions.ensure(db, actor, LOCK, acc, guards.relations(db, actor, acc))
    state_machine.transition(db, 'User Account', acc, acc.username, 'lock_account', actor, g.role)
    db.flush()


def unlock(db: Session, actor: Actor, acc: UserAccount) -> None:
    g = actions.ensure(db, actor, UNLOCK, acc, guards.relations(db, actor, acc))
    state_machine.transition(db, 'User Account', acc, acc.username, 'unlock_account', actor, g.role)
    db.flush()
    from app.services.goal import joiner  # BR-13.1: now eligible, gets goals if his campus already gave (decision 0022 B1)
    joiner.on_new_person(db, acc.emp_code, 'becomes_eligible')


def lock_for_inactive(db: Session, emp_code: str) -> list[str]:
    """BR-30.3: HRMS set the employee Inactive, so the System locks his account (if it is still Active)."""
    acc = db.scalar(select(UserAccount).where(UserAccount.emp_code == emp_code))
    if acc is None or acc.status != 'Active':
        return []
    state_machine.transition(db, 'User Account', acc, acc.username, 'employee_inactive', SYSTEM, 'SYS',
                             reason='HRMS chuyển nhân viên sang Inactive')
    db.flush()
    return [acc.username]
