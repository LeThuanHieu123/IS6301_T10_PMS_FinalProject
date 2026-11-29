"""Roles of a user, recomputed on every request (design 04 §3).

- CHR / CAHR: manually assigned in menu 8.3 (table user_account_role).
- EMP (real rule from INC-5, plan section 4): account Active, employee Active, and a goal sheet in the latest cycle of
  the employee's campus that already has goal sheets, even when that cycle is Published / Closed (design 04 §3, Q-18).
  Example 02/01/2026: CYC-2026 C01 is Active but nobody has a goal sheet yet, so the people of C01 are still Employee
  through CYC-2025; from the first Apply of 15/01/2026 it is CYC-2026 that counts (brief INC-05).
  The interim rule of P3 - INC-4 (designation pms_eligible = Y at a campus) only lives in the INC-5 tests that check
  both rules give the same roles on the sample data.
- L1: has an Active direct report (Reports To = me) who has the EMP role; or is the backup resource of an Inactive
  employee who still has such direct reports (BR-45, Functional_Role ROLE-L1).
"""
from sqlalchemy import and_, exists, func, select
from sqlalchemy.orm import Session, aliased

from app.data.access_tables import Role, UserAccount, UserAccountRole
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.data.org_tables import Employee


def _latest_goal_year(emp):
    """Year of the latest cycle of emp's campus that has at least one goal sheet."""
    gs, cyc = aliased(GoalSheet), aliased(AppraisalCycle)
    return (select(func.max(cyc.appraisal_year)).join(gs, gs.cycle_id == cyc.id).where(cyc.org_code == emp.org_code)
            .correlate_except(gs, cyc).scalar_subquery())


def _employee_role_clause(emp):
    """SQL condition: `emp` (an Employee alias) has the EMP role (real rule, design 04 §3)."""
    gs, cyc = aliased(GoalSheet), aliased(AppraisalCycle)
    has_sheet = (select(gs.goal_sheet_id).join(cyc, cyc.id == gs.cycle_id)
                 .where(gs.emp_code == emp.emp_code, cyc.org_code == emp.org_code, cyc.appraisal_year == _latest_goal_year(emp))
                 .correlate_except(gs, cyc))
    return and_(
        emp.status == 'Active',
        exists(select(UserAccount.username).where(UserAccount.emp_code == emp.emp_code, UserAccount.status == 'Active')
               .correlate_except(UserAccount)),
        exists(has_sheet),
    )


def is_employee_role(db: Session, emp_code: str) -> bool:
    e = aliased(Employee)
    return bool(db.scalar(select(exists(select(e.emp_code).where(e.emp_code == emp_code, _employee_role_clause(e))))))


def team_leads_via_backup(db: Session, emp_code: str) -> list[str]:
    """Inactive employees whose backup resource is emp_code and who still have direct reports (BR-45)."""
    gone = aliased(Employee)
    rep = aliased(Employee)
    q = select(gone.emp_code).where(gone.backup_resource == emp_code, gone.status == 'Inactive',
                                    exists(select(rep.emp_code).where(rep.reports_to == gone.emp_code, rep.emp_code != emp_code,
                                                                      _employee_role_clause(rep))))
    return list(db.scalars(q))


def is_l1_role(db: Session, emp_code: str) -> bool:
    rep = aliased(Employee)
    direct = db.scalar(select(exists(select(rep.emp_code).where(rep.reports_to == emp_code, _employee_role_clause(rep)))))
    return bool(direct) or bool(team_leads_via_backup(db, emp_code))


def manual_roles(db: Session, username: str) -> set[str]:
    codes = db.scalars(select(Role.short).join(UserAccountRole, UserAccountRole.role_code == Role.role_code)
                       .where(UserAccountRole.username == username))
    return set(codes)


def campus_hr_codes(db: Session) -> set[str]:
    """Employees holding the Campus HR role now: their goal sheet is a "goal sheet của Campus HR" (BR-36.9, DR-29)."""
    q = (select(UserAccount.emp_code).join(UserAccountRole, UserAccountRole.username == UserAccount.username)
         .join(Role, Role.role_code == UserAccountRole.role_code).where(Role.short == 'CAHR'))
    return set(db.scalars(q))


def roles_of(db: Session, account: UserAccount) -> frozenset[str]:
    roles = manual_roles(db, account.username)
    if is_employee_role(db, account.emp_code):
        roles.add('EMP')
    me = db.get(Employee, account.emp_code)
    if me is not None and me.status == 'Active' and is_l1_role(db, account.emp_code):
        roles.add('L1')
    return frozenset(roles)
