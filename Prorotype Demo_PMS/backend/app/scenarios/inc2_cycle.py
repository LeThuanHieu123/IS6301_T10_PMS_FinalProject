"""INC-2 scenario (start from reset-demo; real service calls with the right actor).

S-CYC2026  02/01/2026: a Campus HR of each campus clones CYC-2025 into CYC-2026 and activates it (TS-21.1 for the
           5 campuses), giving sheet Appraisal_Cycle B: 5 cycles Active, POL-2026 fixed, lock date 02/05/2026.
           Later increments start from here (goal setting is in January 2026).
"""
import datetime as dt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import jobs, stamps
from app.core.auth import actor_for
from app.core.permissions import grants
from app.data.access_tables import Role, UserAccount, UserAccountRole
from app.data.config_tables import AppraisalCycle
from app.data.org_tables import Employee
from app.scenarios.registry import Scenario, register
from app.services.cycle import activate, cycles

ACTIVATED_ON = dt.date(2026, 1, 2)          # sheet Appraisal_Cycle B: "Ngày kích hoạt"
CAMPUSES = ['C01', 'C02', 'C03', 'C04', 'C05']


def campus_hr(db: Session, org: str) -> str:
    """Username of the first Campus HR of the campus (C01: EMP-027, the Campus HR of TS-21.1)."""
    q = (select(UserAccount.username).join(Employee, Employee.emp_code == UserAccount.emp_code)
         .join(UserAccountRole, UserAccountRole.username == UserAccount.username)
         .join(Role, Role.role_code == UserAccountRole.role_code)
         .where(Role.short == 'CAHR', Employee.org_code == org, UserAccount.status == 'Active').order_by(Employee.emp_code))
    return db.scalars(q).first()


def open_2026(db: Session) -> None:
    jobs.advance_to(db, ACTIVATED_ON)
    for org in CAMPUSES:
        hr = actor_for(db, campus_hr(db, org))
        found = grants(hr, 'PM-09', 'C')
        src = db.scalar(select(AppraisalCycle).where(AppraisalCycle.cycle_code == 'CYC-2025', AppraisalCycle.org_code == org))
        with stamps.acting(db, hr):                          # Tạo / Cập nhật = that Campus HR, like History (CR-017)
            form = cycles.clone_preview(db, hr, found, src.id, 2026)
            new = cycles.create(db, hr, found, form)
            activate.activate(db, hr, found, new['id'])


register(Scenario('S-CYC2026', 'TS-21.1: 5 campus clone CYC-2025 thành CYC-2026 và kích hoạt (chốt POL-2026)',
                  ACTIVATED_ON, open_2026, 'INC-2'))
