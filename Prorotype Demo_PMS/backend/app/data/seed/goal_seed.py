"""Seed layer L3 (INC-5, decision 0009 F3 / G3, CR-001): the goals of cycle 2025, which is already Closed in the xlsx
(5 cycles CYC-2025, POL-2025). Same 49 people as 2026, same KRA - KPI as the templates of their designation (the bản
gốc, no campus part: decision 0009 F3 "không dựng lại lịch sử template, yêu cầu, nhân sự của 2025").

Lines come from the same builder as every other assignment (services/goal/build.py). Each goal sheet was given on
15/01/2025 by the system and submitted by the employee between 03/02 and 27/02/2025 (fixed spread by employee number,
so every reset gives the same data). Status Goal Submitted until INC-6 .. INC-8 load Mid-Year, Year-End, normalization
and publish. The History rows (audit_log) carry the 2025 dates."""
import datetime as dt
from zoneinfo import ZoneInfo

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.data.access_tables import UserAccount
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalLine, GoalSheet
from app.data.org_tables import Designation, Employee
from app.data.system_tables import AuditLog
from app.data.template_tables import Template, TemplateApplicableCampus, TemplateDesignation
from app.services.goal import build
from app.services.template import content

TZ = ZoneInfo('Asia/Ho_Chi_Minh')
YEAR = 2025
GIVEN_AT = dt.datetime(2025, 1, 15, 8, 0, tzinfo=TZ)
EXPECTED_L3 = {'goal_sheet_2025': 43}             # v20 (CR-023): Principal, Vice Principal có PMS eligible = N


def _submitted_at(emp_code: str) -> dt.datetime:
    n = int(emp_code.split('-')[-1])
    return dt.datetime(2025, 2, 3, 9, 0, tzinfo=TZ) + dt.timedelta(days=n % 25, minutes=n)


def _template_of(db: Session, emp: Employee) -> str:
    q = (select(Template.template_code).join(TemplateDesignation, TemplateDesignation.template_code == Template.template_code)
         .join(TemplateApplicableCampus, TemplateApplicableCampus.template_code == Template.template_code)
         .where(TemplateDesignation.designation_code == emp.designation_code, TemplateApplicableCampus.org_code == emp.org_code))
    codes = sorted(set(db.scalars(q)))
    if len(codes) != 1:
        raise RuntimeError(f'Seed L3: {emp.emp_code} khớp {codes}, cần đúng một template')
    return codes[0]


def _audit(db: Session, key: str, event: str, before: str | None, after: str, emp: str | None, role: str, at: dt.datetime) -> None:
    db.add(AuditLog(entity='Goal Sheet', entity_key=key, event=event, from_status=before, to_status=after, actor_emp=emp,
                    actor_role=role, reason='Dữ liệu nạp chu kỳ 2025' if role == 'SYS' else None, biz_date=at.date(), biz_at=at,
                    real_at=dt.datetime.now(TZ)))


def _people(db: Session) -> list[Employee]:
    q = (select(Employee).join(Designation, Designation.designation_code == Employee.designation_code)
         .join(UserAccount, UserAccount.emp_code == Employee.emp_code)
         .where(Employee.status == 'Active', Designation.pms_eligible == 'Y', UserAccount.status == 'Active')
         .order_by(Employee.emp_code))
    return list(db.scalars(q))


def seed_l3(db: Session) -> dict[str, int]:
    cycles = {c.org_code: c for c in db.scalars(select(AppraisalCycle).where(AppraisalCycle.appraisal_year == YEAR))}
    contents: dict[str, dict] = {}
    for emp in _people(db):
        c = cycles.get(emp.org_code)
        if c is None:
            continue                                                    # HQ has no cycle
        code = _template_of(db, emp)
        if code not in contents:
            contents[code] = content.build(db, db.get(Template, code))
        at = _submitted_at(emp.emp_code)
        gs = GoalSheet(goal_sheet_id=build.sheet_code(db, YEAR, emp.emp_code), cycle_id=c.id, cycle_code=c.cycle_code,
                       emp_code=emp.emp_code, template_code=code, l1_emp_code=emp.reports_to, calibration_pool=c.org_code,
                       status='Goal Submitted', source_version=f'{code} ({c.org_code}, dữ liệu 2025)', goal_due=c.goal_deadline,
                       goal_submitted_at=at, goal_submitted_by=emp.emp_code, created_by='SYS', created_at=GIVEN_AT,
                       updated_by=emp.emp_code, updated_at=at)
        db.add(gs)
        db.flush()
        viewed = {x['kpi_code']: at - dt.timedelta(hours=1) for x in build.lines_of(contents[code])}
        build.write_lines(db, gs, contents[code], viewed)
        _audit(db, gs.goal_sheet_id, 'auto_assign_goal', None, 'Assigned', None, 'SYS', GIVEN_AT)
        _audit(db, gs.goal_sheet_id, 'submit_goal', 'Assigned', 'Goal Submitted', emp.emp_code, 'EMP', at)
    db.flush()
    n = db.scalar(select(func.count()).select_from(GoalSheet).join(AppraisalCycle, AppraisalCycle.id == GoalSheet.cycle_id)
                  .where(AppraisalCycle.appraisal_year == YEAR))
    lines = db.scalar(select(func.count()).select_from(GoalLine))
    if not lines:
        raise RuntimeError('Seed L3: không có goal line nào')
    return {'goal_sheet_2025': n}
