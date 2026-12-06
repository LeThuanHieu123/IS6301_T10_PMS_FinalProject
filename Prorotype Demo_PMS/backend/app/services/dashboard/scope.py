"""The report role matrix from docx 5.1.1 and row scopes from PM-37."""
from dataclasses import dataclass
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.context import Actor
from app.core.errors import Forbidden
from app.core.roles import campus_hr_codes
from app.core.scope import org_subtree, team_heads
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.data.org_tables import Designation, Employee
from app.services.goal.assign import campus_people
from app.services.midyear.rater import rater_of
from app.services.normalization.pool import cycles_of_year

REPORTS = {
    'D1': ('Tiến độ chu kỳ', ('CHR', 'CAHR', 'L1')),
    'D2': ('Giao mục tiêu và ngoại lệ', ('CHR', 'CAHR')),
    'D3': ('Template và phê duyệt', ('CHR', 'CAHR')),
    'D4': ('Tự đánh giá Year-End và gia hạn', ('CHR', 'CAHR', 'L1')),
    'D5': ('Chênh lệch Self và L1', ('CHR', 'CAHR', 'L1')),
    'D6': ('Xu hướng đánh giá của L1', ('CHR', 'CAHR')),
    'D7': ('Phân bố rating', ('CHR', 'CAHR', 'L1')),
    'D8': ('Phân tích KPI / KRA', ('CHR', 'CAHR')),
    'D9': ('Kết quả và lịch sử cá nhân', ('CHR', 'CAHR', 'L1', 'EMP')),
    'D10': ('Tác động chuẩn hóa', ('CHR', 'CAHR')),
}


@dataclass(frozen=True)
class Filters:
    org: str | None = None
    department: str | None = None
    l1: str | None = None
    category: str | None = None
    employee: str | None = None


@dataclass(frozen=True)
class Entry:
    sheet: GoalSheet
    employee: Employee
    designation: Designation
    cycle: AppraisalCycle
    role: str


class Scope:
    def __init__(self, db: Session, actor: Actor, roles: set[str]):
        self.db = db
        self.actor = actor
        self.roles = roles
        self.campuses = org_subtree(db, actor.org_code) if 'CAHR' in roles else set()
        self.campus_hr = set(campus_hr_codes(db)) if self.campuses else set()
        self.heads = set(team_heads(db, actor)) if 'L1' in roles else set()

    def can_open(self, report_id: str, cycles: list[AppraisalCycle]) -> bool:
        roles = self.roles.intersection(REPORTS[report_id][1])
        if report_id == 'D10' and 'CHR' not in roles:
            return 'CAHR' in roles and any(self.campus_published(c) for c in cycles)
        return bool(roles)

    def campus_published(self, cycle: AppraisalCycle) -> bool:
        return cycle.org_code in self.campuses and cycle.status in ('Published', 'Closed')

    def role(self, gs: GoalSheet, employee: Employee, cycle: AppraisalCycle, report_id: str) -> str | None:
        roles = self.roles.intersection(REPORTS[report_id][1])
        if gs.emp_code == self.actor.emp_code:
            return 'EMP' if report_id == 'D9' and 'EMP' in roles else None
        if 'CHR' in roles:
            return 'CHR'
        if 'CAHR' in roles and cycle.org_code in self.campuses:
            if gs.emp_code in self.campus_hr:
                return None  # BR-36.9 applies even when the Campus HR also manages this person.
            if report_id != 'D10' or self.campus_published(cycle):
                return 'CAHR'
        if 'L1' in roles and gs.emp_code != self.actor.emp_code and employee.status == 'Active':
            if employee.reports_to in self.heads:
                return 'L1'
        return None

    def pending_goals(self, cycles: list[AppraisalCycle], report_id: str, seen) -> list[Entry]:
        result = []
        roles = self.roles.intersection(REPORTS[report_id][1])
        for c in cycles:
            if c.status not in ('Active', 'Goal Setting') or (
                'CHR' not in roles and not (c.org_code in self.campuses or 'L1' in roles)
            ):
                continue
            for employee in campus_people(self.db, c):
                if (c.id, employee.emp_code) in seen:
                    continue
                sheet = GoalSheet(emp_code=employee.emp_code, status='Chưa giao', calibration_pool=c.org_code)
                role = self.role(sheet, employee, c, report_id)
                if role:
                    designation = self.db.get(Designation, employee.designation_code)
                    result.append(Entry(sheet, employee, designation, c, role))
        return result

    def entries(self, year: int, report_id: str) -> list[Entry]:
        q = (select(GoalSheet, Employee, Designation, AppraisalCycle)
             .join(Employee, Employee.emp_code == GoalSheet.emp_code)
             .join(Designation, Designation.designation_code == Employee.designation_code)
             .join(AppraisalCycle, AppraisalCycle.id == GoalSheet.cycle_id)
             .where(AppraisalCycle.appraisal_year == year, AppraisalCycle.status != 'Draft')
             .order_by(Employee.emp_code))
        records = self.db.execute(q).all()
        rows = [Entry(gs, e, d, c, role) for gs, e, d, c in records
                if (role := self.role(gs, e, c, report_id)) is not None]
        if report_id in ('D1', 'D2'):
            seen = {(c.id, e.emp_code) for _, e, _, c in records}
            rows.extend(self.pending_goals(cycles_of_year(self.db, year), report_id, seen))
        return rows


def report_scope(db: Session, actor: Actor, roles: set[str], report_id: str, year: int) -> Scope:
    scope = Scope(db, actor, roles)
    if not scope.can_open(report_id, cycles_of_year(db, year)):
        raise Forbidden('PM-37', 'Bạn không có quyền xem báo cáo này trong chu kỳ đã chọn')
    return scope


def l1_key(db: Session, row: Entry, report_id: str) -> str | None:
    gs = row.sheet
    if report_id in ('D5', 'D6'):
        return gs.ye_l1_submitted_by or gs.l1_emp_code
    if gs.status == 'Published':
        return gs.l1_emp_code
    return rater_of(db, gs)[0]


def matches(db: Session, row: Entry, f: Filters, report_id: str) -> bool:
    values = ((f.org, row.cycle.org_code), (f.department, row.employee.dept_code),
              (f.l1, l1_key(db, row, report_id) if f.l1 else None),
              (f.category, row.designation.employee_category), (f.employee, row.employee.emp_code))
    return all(want is None or want == actual for want, actual in values)


def default_year(db: Session, today: date) -> int:
    years = available_years(db)
    return today.year if today.year in years or not years else years[0]


def available_years(db: Session) -> list[int]:
    stmt = select(AppraisalCycle.appraisal_year).distinct()
    return list(db.scalars(stmt.order_by(AppraisalCycle.appraisal_year.desc())))
