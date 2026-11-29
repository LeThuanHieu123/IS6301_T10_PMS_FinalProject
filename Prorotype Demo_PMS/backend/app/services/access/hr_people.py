"""Who receives a notification addressed to "Corporate HR" about one campus (INC-2; brief INC-02, chỗ tự diễn giải):
the Corporate HR whose campus phụ trách (menu 8.3) includes that campus, since campus phụ trách splits the work
(BR-12.1); if nobody is in charge of it, every Corporate HR. Only Active accounts of Active employees."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.scope import org_subtree
from app.data.access_tables import Role, UserAccount, UserAccountCampus, UserAccountRole
from app.data.org_tables import Employee


def _active_chr():
    return (select(UserAccount.emp_code).join(UserAccountRole, UserAccountRole.username == UserAccount.username)
            .join(Role, Role.role_code == UserAccountRole.role_code).join(Employee, Employee.emp_code == UserAccount.emp_code)
            .where(Role.short == 'CHR', UserAccount.status == 'Active', Employee.status == 'Active'))


def corporate_hr(db: Session) -> list[str]:
    return sorted(set(db.scalars(_active_chr())))


def campus_hr(db: Session, org_code: str) -> list[str]:
    """Every Active Campus HR of a campus (C01 has 3: EMP-027, EMP-074, EMP-075): who gets the notifications of the bản
    campus (REQUEST_AUTO_REJECTED, REQUEST_WITHDRAWN_BY_REVOKE, brief INC-04)."""
    q = (select(UserAccount.emp_code).join(UserAccountRole, UserAccountRole.username == UserAccount.username)
         .join(Role, Role.role_code == UserAccountRole.role_code).join(Employee, Employee.emp_code == UserAccount.emp_code)
         .where(Role.short == 'CAHR', UserAccount.status == 'Active', Employee.status == 'Active',
                Employee.org_code.in_(org_subtree(db, org_code))))
    return sorted(set(db.scalars(q)))


def campuses_in_charge(db: Session, emp_code: str | None) -> list[str]:
    """Campus phụ trách of a Corporate HR (menu 8.3): only a display priority (BR-12.1, DR-06), never a filter."""
    q = (select(UserAccountCampus.org_code).join(UserAccount, UserAccount.username == UserAccountCampus.username)
         .where(UserAccount.emp_code == emp_code))
    return sorted(set(db.scalars(q)))


def corporate_hr_for_campus(db: Session, org_code: str) -> list[str]:
    q = _active_chr().join(UserAccountCampus, UserAccountCampus.username == UserAccount.username) \
        .where(UserAccountCampus.org_code == org_code)
    return sorted(set(db.scalars(q))) or corporate_hr(db)
