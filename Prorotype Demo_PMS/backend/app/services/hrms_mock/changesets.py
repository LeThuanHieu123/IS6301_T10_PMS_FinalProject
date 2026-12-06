"""Ready-made HRMS change sets for TS-33 (brief INC-1 §4). Each set can run once; the order is checked.

- emp037-leaves: EMP-037 (Segment Coordinator C02, L1 of EMP-038/039/040) leaves; Reports To of the 3 teachers unchanged.
- new-coordinator-c02: HRMS sends the new Coordinator's profile from onboarding and moves Reports To to him.
  The profile is invented for the demo (not in xlsx v9.3): EMP-073, same unit / department / designation as EMP-037.
  Creating his account is a separate Corporate HR step in 8.3 (create_account).
- emp002-leaves: EMP-002 (Director, Academics, L1 of the 5 Principals) leaves; his backup (CEO) has no account.
- teacher-a-c03 / teacher-b-c03 (INC-5, TS-35.1): two new teachers of C03 from onboarding.
"""
from collections.abc import Callable
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.core.errors import NotFound, RuleError
from app.data.org_tables import Employee
from app.services.hrms_mock import apply

NEW_COORDINATOR = {
    'emp_code': 'EMP-073', 'full_name': 'Mai Đức Khang', 'work_email': 'khang.md.073@growthgroup.demo',
    'org_code': 'C02', 'dept_code': 'DEP-ACA', 'designation_code': 'DES-COOR', 'reports_to': 'EMP-036',
    'functional_manager': None, 'team': None, 'backup_resource': 'EMP-036', 'status': 'Active',
}
TEAM_037 = ('EMP-038', 'EMP-039', 'EMP-040')
# TS-35.1 (INC-5): two teachers of C03 invented for the test (not in the xlsx), same unit / department / designation and
# Reports To as EMP-048. A joins on 15/06/2026 (gets a goal sheet once his account exists), B on 05/08/2026 (none, BR-13.3).
TEACHER_A = {
    'emp_code': 'EMP-080', 'full_name': 'Vũ Thảo Nguyên', 'work_email': 'nguyen.vt.080@growthgroup.demo',
    'org_code': 'C03', 'dept_code': 'DEP-ACA', 'designation_code': 'DES-TCH', 'reports_to': 'EMP-046',
    'functional_manager': None, 'team': None, 'backup_resource': 'EMP-048', 'status': 'Active',
}
TEACHER_B = {**TEACHER_A, 'emp_code': 'EMP-081', 'full_name': 'Đặng Quốc Bình', 'work_email': 'binh.dq.081@growthgroup.demo'}


def _joiner(profile: dict, set_id: str) -> Callable[[Session, dict], None]:
    def run(db: Session, out: dict) -> None:
        apply.add_employee(db, set_id, profile, out)
    return run


@dataclass(frozen=True)
class ChangeSet:
    id: str
    title: str
    description: str
    applied: Callable[[Session], bool]
    run: Callable[[Session, dict], None]


def _inactive(code: str) -> Callable[[Session], bool]:
    return lambda db: db.get(Employee, code).status == 'Inactive'


def _leave(code: str, set_id: str) -> Callable[[Session, dict], None]:
    def run(db: Session, out: dict) -> None:
        apply.set_status(db, set_id, apply.employee(db, code), 'Inactive', out)
    return run


def _new_coordinator(db: Session, out: dict) -> None:
    if db.get(Employee, 'EMP-037').status != 'Inactive':
        raise RuleError('DEMO', 'Chạy "EMP-037 nghỉ việc" trước: HRMS chỉ gửi nhân viên thay khi vị trí đã trống')
    apply.add_employee(db, 'new-coordinator-c02', NEW_COORDINATOR, out)
    for code in TEAM_037:
        apply.set_reports_to(db, 'new-coordinator-c02', apply.employee(db, code), 'EMP-073', out)


CHANGESETS = {c.id: c for c in [
    ChangeSet('emp037-leaves', 'EMP-037 nghỉ việc',
              'HRMS chuyển Hoàng Gia Huy (EMP-037, Segment Coordinator C02) sang Inactive; Reports To của EMP-038/039/040 chưa đổi.',
              _inactive('EMP-037'), _leave('EMP-037', 'emp037-leaves')),
    ChangeSet('new-coordinator-c02', 'Coordinator mới thay EMP-037',
              'HRMS gửi hồ sơ EMP-073 Mai Đức Khang (từ onboarding) và đổi Reports To của EMP-038/039/040 sang nhân viên mới. '
              'Tạo tài khoản là bước riêng của Corporate HR ở 8.3.',
              lambda db: db.get(Employee, 'EMP-073') is not None, _new_coordinator),
    ChangeSet('emp002-leaves', 'EMP-002 nghỉ việc',
              'HRMS chuyển Trần Quốc Bảo (EMP-002, Director Academics, L1 của 5 Principal) sang Inactive; backup là CEO chưa có tài khoản.',
              _inactive('EMP-002'), _leave('EMP-002', 'emp002-leaves')),
    ChangeSet('teacher-a-c03', 'Giáo viên A vào C03',
              'HRMS gửi hồ sơ EMP-080 Vũ Thảo Nguyên (Teacher C03, Reports To EMP-046) cho TS-35.1. Tạo tài khoản là bước riêng '
              'của Corporate HR ở 8.3; có tài khoản tới hết 31/07 thì được giao goal sheet (BR-13.2).',
              lambda db: db.get(Employee, 'EMP-080') is not None, _joiner(TEACHER_A, 'teacher-a-c03')),
    ChangeSet('teacher-b-c03', 'Giáo viên B vào C03',
              'HRMS gửi hồ sơ EMP-081 Đặng Quốc Bình (Teacher C03) cho TS-35.1. Vào sau 31/07 thì không có goal sheet của chu '
              'kỳ, không được rating (BR-13.3).',
              lambda db: db.get(Employee, 'EMP-081') is not None, _joiner(TEACHER_B, 'teacher-b-c03')),
]}


def list_sets(db: Session) -> list[dict]:
    return [{'id': c.id, 'title': c.title, 'description': c.description, 'applied': c.applied(db)} for c in CHANGESETS.values()]


def run(db: Session, set_id: str) -> dict:
    cs = CHANGESETS.get(set_id)
    if cs is None:
        raise NotFound(f'Không có bộ thay đổi {set_id}')
    if cs.applied(db):
        raise RuleError('DEMO', f'"{cs.title}" đã chạy rồi; muốn chạy lại thì reset demo')
    out = apply.new_result()
    cs.run(db, out)
    return out
