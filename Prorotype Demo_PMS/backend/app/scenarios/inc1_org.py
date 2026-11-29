"""INC-1 scenarios for TS-33.1 (start from reset-demo; real service calls with the right actor).

S-TS33-VACANT    EMP-037 leaves (HRMS mock): account locked, vacant box with backup EMP-036 on the org chart.
S-TS33-REPLACED  then HRMS sends the new Coordinator EMP-073 and moves Reports To; Corporate HR EMP-007 (campus C02)
                 creates his account in 8.3.
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import stamps
from app.core.auth import actor_for
from app.core.config import settings
from app.data.access_tables import UserAccount
from app.scenarios.registry import Scenario, register
from app.services.access import accounts
from app.services.hrms_mock import changesets

CHR_C02 = 'EMP-007'


def vacant(db: Session) -> None:
    changesets.run(db, 'emp037-leaves')


def replaced(db: Session) -> None:
    vacant(db)
    changesets.run(db, 'new-coordinator-c02')
    hr = actor_for(db, db.scalar(select(UserAccount.username).where(UserAccount.emp_code == CHR_C02)))
    with stamps.acting(db, hr):                              # Tạo = EMP-007 (CR-017)
        accounts.create(db, hr, 'EMP-073', [], [])


register(Scenario('S-TS33-VACANT', 'TS-33.1: EMP-037 nghỉ việc, vị trí trống, backup EMP-036 làm thay',
                  settings.start_date, vacant, 'INC-1'))
register(Scenario('S-TS33-REPLACED', 'TS-33.1: Coordinator mới EMP-073 thay EMP-037, đã có tài khoản',
                  settings.start_date, replaced, 'INC-1'))
