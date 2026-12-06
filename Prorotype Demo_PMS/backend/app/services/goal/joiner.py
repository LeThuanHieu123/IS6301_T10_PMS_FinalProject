"""People who join after the first Apply of their campus (BR-13.2, BR-13.3, TS-35.1; statuses.yaml events
hrms_new_employee, create_account, and becomes_eligible: an account unlocked or a designation set PMS eligible = Y, v19
decision 0022 B1, since menu 3 has no Apply that would pick them up).

A person gets a goal sheet on the first day all three hold: HRMS profile Active with a PMS eligible designation, and an
Active PMS account; only after the campus gave goals once in its running cycle and until the end of the Mid-Year close
(31/07). The bản đang dùng of the campus that day is used (DR-09). Before the first Apply nothing happens here: the
first Apply picks the person up. Example TS-35.1: HRMS sends teacher A of C03 on 15/06/2026, Corporate HR makes his
account the same day -> GS-2026-080 Assigned on 15/06, reminder deadline 22/06; teacher B joins on 05/08 -> nothing."""
from sqlalchemy.orm import Session

from app.core import clock
from app.data.goal_tables import GoalSheet
from app.data.org_tables import Employee
from app.services.goal import assign, cycles


def on_new_person(db: Session, emp_code: str, event: str) -> GoalSheet | None:
    """event = 'hrms_new_employee' (HRMS sent the profile) or 'create_account' (menu 8.3 made the account)."""
    emp = db.get(Employee, emp_code)
    if emp is None or not assign.eligible(db, emp):
        return None
    c = cycles.running(db, emp.org_code)
    if c is None or not cycles.started(db, c) or cycles.assign_block(c, clock.today(db)) is not None:
        return None                                                     # BR-13.3: after 31/07 no goal sheet
    if assign.sheet_of(db, c, emp.emp_code) is not None:
        return None
    return assign.assign_one(db, c, emp, event, REASON.get(event, event))


REASON = {'hrms_new_employee': 'HRMS đưa hồ sơ nhân viên mới vào PMS', 'create_account': 'Tài khoản PMS vừa được tạo (menu 8.3)',
          'becomes_eligible': 'Vừa đủ điều kiện (tài khoản được mở khóa hoặc chức danh bật PMS eligible)'}
