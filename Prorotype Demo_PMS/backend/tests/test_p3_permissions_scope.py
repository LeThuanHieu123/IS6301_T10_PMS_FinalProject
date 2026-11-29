"""P3: scope (campus / self / team incl. backup, BR-45) and permission choice by relation (G3 findings 1 and 3)."""
from sqlalchemy import select

from app.core.auth import actor_for
from app.core.permissions import grants, pick
from app.core.roles import roles_of
from app.core.scope import employee_filter, employee_filter_any, relations_to_employee
from app.data.access_tables import UserAccount
from app.data.org_tables import Employee


def _actor(db, emp_code):
    username = db.scalar(select(UserAccount.username).where(UserAccount.emp_code == emp_code))
    return actor_for(db, username)


def _codes(db, cond):
    return sorted(db.scalars(select(Employee.emp_code).where(cond)))


def test_scope_campus_and_self(db):
    cahr = _actor(db, 'EMP-027')                       # Campus HR at C01
    campus = _codes(db, employee_filter(db, cahr, 'campus'))
    assert len(campus) == 21 and all(c.startswith('EMP-0') for c in campus)      # v10 (CR-006): C01 has 21
    assert {db.get(Employee, c).org_code for c in campus} == {'C01'}
    assert _codes(db, employee_filter(db, cahr, 'self')) == ['EMP-027']


def test_scope_team_is_direct_reports_without_self(db):
    l1 = _actor(db, 'EMP-020')
    assert _codes(db, employee_filter(db, l1, 'team')) == ['EMP-021', 'EMP-022', 'EMP-023']


def test_backup_of_inactive_l1_gets_that_team(db):
    """TS-33 data: EMP-037 (L1 of EMP-038/039/040) leaves; his backup EMP-036 acts for him (BR-45)."""
    before = _codes(db, employee_filter(db, _actor(db, 'EMP-036'), 'team'))
    db.get(Employee, 'EMP-037').status = 'Inactive'
    db.flush()
    after = _codes(db, employee_filter(db, _actor(db, 'EMP-036'), 'team'))
    assert set(after) - set(before) == {'EMP-038', 'EMP-039', 'EMP-040'}
    assert 'EMP-037' in before and 'EMP-037' not in after          # the person who left is out of the team


def test_backup_without_own_reports_gets_l1_only_through_backup(db):
    """Constructed case: EMP-022 (teacher, no direct report) becomes backup of EMP-020, who leaves.
    EMP-022 gets the L1 role only through the backup rule, and his team excludes his own record (BR-45.4)."""
    teacher = db.get(UserAccount, db.scalar(select(UserAccount.username).where(UserAccount.emp_code == 'EMP-022')))
    assert roles_of(db, teacher) == frozenset({'EMP'})
    db.get(Employee, 'EMP-020').backup_resource = 'EMP-022'
    db.get(Employee, 'EMP-020').status = 'Inactive'
    db.flush()
    assert roles_of(db, teacher) == frozenset({'EMP', 'L1'})
    assert _codes(db, employee_filter(db, _actor(db, 'EMP-022'), 'team')) == ['EMP-021', 'EMP-023']
    new_l1 = db.get(Employee, 'EMP-020').reports_to                  # HRMS moves the team to a new L1
    for code in ('EMP-021', 'EMP-022', 'EMP-023'):
        db.get(Employee, code).reports_to = new_l1
    db.flush()
    assert roles_of(db, teacher) == frozenset({'EMP'})                 # backup role ends with the vacancy


def test_multi_role_union_of_rows(db):
    l1_emp = _actor(db, 'EMP-020')                    # L1 + Employee
    found = grants(l1_emp, 'PM-17', 'R')              # L1 R/team only (Employee has X/self, not R)
    assert [g.role for g in found] == ['L1']
    both = grants(l1_emp, 'PM-35', 'R')               # L1 R/team and EMP R/self
    rows = _codes(db, employee_filter_any(db, l1_emp, [g.grant.scope for g in both]))
    assert rows == ['EMP-020', 'EMP-021', 'EMP-022', 'EMP-023']


def test_pick_grant_by_relation(db):
    l1_emp = _actor(db, 'EMP-020')
    own, report, other = (db.get(Employee, c) for c in ('EMP-020', 'EMP-021', 'EMP-030'))
    final = grants(l1_emp, 'PM-35', 'R')
    assert pick(final, relations_to_employee(db, l1_emp, own)).role == 'EMP'
    assert pick(final, relations_to_employee(db, l1_emp, report)).role == 'L1'
    assert pick(final, relations_to_employee(db, l1_emp, other)) is None
    submit = grants(l1_emp, 'PM-17', 'X')              # submit goals: Employee only
    assert pick(submit, relations_to_employee(db, l1_emp, own), own_appraisal=True).role == 'EMP'
    assert pick(submit, relations_to_employee(db, l1_emp, report)) is None


def test_campus_hr_has_no_hr_rights_on_own_appraisal(db):
    """DR-29 (Q-14 decided 10/11/2026): Campus HR who is also appraised cannot extend his own self-rating deadline (PM-23)."""
    cahr = _actor(db, 'EMP-027')
    ext = grants(cahr, 'PM-23', 'X')
    assert [g.role for g in ext] == ['CAHR']
    own, colleague = db.get(Employee, 'EMP-027'), db.get(Employee, 'EMP-022')
    assert pick(ext, relations_to_employee(db, cahr, own), own_appraisal=True) is None
    assert pick(ext, relations_to_employee(db, cahr, colleague), own_appraisal=True).role == 'CAHR'
