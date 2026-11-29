"""INC-5 people who join mid-cycle (brief INC-05 AC-6): TS-35.1, BR-13.2, BR-13.3, DR-09, statuses.yaml events
create_account and hrms_new_employee (CR004_2 finding 1)."""
import datetime as dt

import pytest
from conftest import login
from inc5_helpers import (
    CAHR_C03,
    CAHR_C05,
    CHR_004,
    CHR_007,
    CHR_011,
    apply_all_new,
    apply_template,
    detail,
    go,
    goals_2026,
    lines,
    listing,
    redesignate,
    requests_2026,
    sheet,
    view_all,
)
from sqlalchemy import select

from app.data.access_tables import UserAccount
from app.data.campus_tables import CampusRequest
from app.data.org_tables import Employee
from app.data.system_tables import Notification
from app.scenarios.inc3_library import publish_2026
from app.services.goal import joiner
from app.services.hrms_mock import changesets


def _hrms(client, h, set_id: str):
    r = client.post(f'/api/demo/hrms/changesets/{set_id}', headers=h)
    assert r.status_code == 200, r.text


def _account(client, h, emp: str) -> dict:
    r = client.post('/api/accounts', json={'emp_code': emp, 'manual_roles': [], 'campuses': []}, headers=h)
    assert r.status_code == 200, r.text
    return r.json()


@pytest.mark.ts('TS-35.1')
@pytest.mark.br('BR-13.2', 'BR-13.3')
@pytest.mark.req('TR-goal_sheet.create_account>assigned')
def test_ts35_1_teacher_a_gets_goals_teacher_b_does_not(client, db):
    goals_2026(db)
    go(db, dt.date(2026, 6, 15))
    hr = login(client, CHR_007)
    _hrms(client, hr, 'teacher-a-c03')
    assert sheet(db, 'EMP-080') is None                                   # no account yet: not all three conditions
    acc = _account(client, hr, 'EMP-080')
    gs = sheet(db, 'EMP-080')
    assert (gs.goal_sheet_id, gs.status, gs.template_code, gs.goal_due) == ('GS-2026-080', 'Assigned', 'TPL-TCH', dt.date(2026, 6, 22))
    assert gs.source_version == 'TPL-TCH v1 (C03, Applied)' and acc['roles'] == ['EMP']
    go(db, dt.date(2026, 6, 20))
    me = login(client, acc['username'])
    d = detail(client, me, gs.goal_sheet_id)
    view_all(client, me, d)
    assert client.post(f'/api/goal-sheets/{gs.goal_sheet_id}/submit', json={'revision': d['revision']}, headers=me).status_code == 200
    go(db, dt.date(2026, 8, 5))
    _hrms(client, hr, 'teacher-b-c03')
    go(db, dt.date(2026, 8, 6))
    _account(client, hr, 'EMP-081')
    assert sheet(db, 'EMP-081') is None                                   # BR-13.3: after 31/07 no goal sheet of the cycle
    rows = {r['emp_code']: r for r in listing(client, login(client, CAHR_C03))['rows']}
    late = rows['EMP-081']                                                # v19 (decision 0023 B1): a row "Không được giao"
    assert rows['EMP-080']['goal_sheet_id'] and (late['goal_sheet_id'], late['assign_result']) == (None, 'Không được giao')
    assert 'BR-13.3' in late['exception_note']


@pytest.mark.br('BR-13.2')
def test_ts35_1_variant_account_one_day_later(client, db):
    """CR004_2 finding 1: HRMS sends A on 15/06, the account is made on 16/06 -> goals on 16/06, reminder 23/06."""
    goals_2026(db)
    go(db, dt.date(2026, 6, 15))
    hr = login(client, CHR_007)
    _hrms(client, hr, 'teacher-a-c03')
    go(db, dt.date(2026, 6, 16))
    _account(client, hr, 'EMP-080')
    assert sheet(db, 'EMP-080').goal_due == dt.date(2026, 6, 23)


def _apply_2_2(client, h, code: str, org: str, mode: str = 'follow'):
    r = apply_template(client, h, code, org, mode)
    assert r.status_code == 200, r.text


def test_before_the_first_apply_nothing_is_given(client, db):
    """BR-13.2 'sau lần giao đầu': before the campus pressed Apply, nothing; its first Apply at 2.2 picks the person up
    (v19, decision 0022 B1)."""
    publish_2026(db)
    go(db, dt.date(2026, 1, 14))
    hr = login(client, CHR_007)
    _hrms(client, hr, 'teacher-a-c03')
    _account(client, hr, 'EMP-080')
    assert sheet(db, 'EMP-080') is None
    _apply_2_2(client, login(client, CAHR_C03), 'TPL-TCH', 'C03')
    assert sheet(db, 'EMP-080').status == 'Assigned'


@pytest.mark.req('DR-09')
def test_joiner_after_the_campus_version_changed_gets_the_new_one(client, db):
    """REQ-005 approved on 20/04 (C03 adds ACA-05 to TPL-TCH) and Applied by C03 (v19, decision 0022 B2): teacher A joining
    afterwards gets the new bản đang dùng."""
    requests_2026(db)
    r = db.scalar(select(CampusRequest).where(CampusRequest.status == 'Waiting Approval'))
    assert client.post(f'/api/campus-requests/{r.req_code}/approve', json={}, headers=login(client, CHR_011)).status_code == 200
    _apply_2_2(client, login(client, CAHR_C03), 'TPL-TCH', 'C03', 'approved')
    go(db, dt.date(2026, 4, 25))
    hr = login(client, CHR_007)
    _hrms(client, hr, 'teacher-a-c03')
    _account(client, hr, 'EMP-080')
    assert 'ACA-05' in lines(db, sheet(db, 'EMP-080')) and sheet(db, 'EMP-080').source_version == 'TPL-TCH v1 (C03, Applied)'


@pytest.mark.req('TR-goal_sheet.hrms_new_employee>assigned', 'TR-goal_sheet.hrms_new_employee>exception',
                 'TR-goal_sheet.create_account>exception')
def test_profile_that_already_has_an_account_and_the_exception_case(client, db):
    """statuses.yaml hrms_new_employee: HRMS sends a profile whose account already exists (the usual order is profile,
    then account = create_account); with no usable template the person lands in Exception (BR-14.2)."""
    goals_2026(db)
    go(db, dt.date(2026, 6, 15))
    db.add(Employee(**changesets.TEACHER_A))
    db.flush()
    db.add(UserAccount(username=changesets.TEACHER_A['work_email'], emp_code='EMP-080', status='Active', created_by='SYS',
                       created_at=dt.datetime(2026, 6, 15, 8, 0), updated_by='SYS', updated_at=dt.datetime(2026, 6, 15, 8, 0)))
    db.flush()
    gs = joiner.on_new_person(db, 'EMP-080', 'hrms_new_employee')
    assert gs.status == 'Assigned'
    hr = login(client, CHR_011)
    t = client.get('/api/templates/TPL-TCH', headers=hr).json()
    assert client.post('/api/templates/TPL-TCH/revoke', json={'revision': t['revision'], 'reason': 'Sửa'}, headers=hr).status_code == 200
    db.add(Employee(**changesets.TEACHER_B))
    db.flush()
    db.add(UserAccount(username=changesets.TEACHER_B['work_email'], emp_code='EMP-081', status='Active', created_by='SYS',
                       created_at=dt.datetime(2026, 6, 15, 8, 0), updated_by='SYS', updated_at=dt.datetime(2026, 6, 15, 8, 0)))
    db.flush()
    b = joiner.on_new_person(db, 'EMP-081', 'hrms_new_employee')
    assert (b.status, b.exception_reason) == ('Exception', 'no_template')       # BR-38.5: TPL-TCH Revoked
    go(db, dt.date(2026, 6, 16))
    c = Employee(**{**changesets.TEACHER_B, 'emp_code': 'EMP-082', 'work_email': 'c.082@growthgroup.demo'})
    db.add(c)
    db.flush()
    _account(client, login(client, CHR_007), 'EMP-082')
    assert (sheet(db, 'EMP-082').status, sheet(db, 'EMP-082').exception_reason) == ('Exception', 'no_template')


@pytest.mark.br('BR-13.1', 'BR-14.2')
@pytest.mark.req('TR-goal_sheet.becomes_eligible>exception')
def test_designation_set_eligible_with_no_template_lands_in_exception(client, db):
    """Menu 7: Corporate HR sets PMS eligible = Y on a designation after the campus pressed Apply (v19, decision 0022 B1).
    Its people get a goal sheet at once; here no Published template lists DES-AST, so EMP-068 lands in "chưa có template"
    and Corporate HR + Campus HR are told (BR-14.2, decision 0022 B4). C03 has not pressed Apply: EMP-049 waits."""
    publish_2026(db)
    chr_ = login(client, CHR_004)
    assert client.patch('/api/designations/DES-AST/pms-eligible', json={'pms_eligible': 'N'}, headers=chr_).status_code == 200
    redesignate(client, chr_, 'TPL-AST', remove=('DES-AST',))
    go(db, dt.date(2026, 1, 14))
    apply_all_new(client, login(client, CAHR_C05), 'C05')
    assert sheet(db, 'EMP-068') is None                                       # not eligible at the Apply
    assert client.patch('/api/designations/DES-AST/pms-eligible', json={'pms_eligible': 'Y'}, headers=chr_).status_code == 200
    db.expire_all()
    gs = sheet(db, 'EMP-068')
    assert (gs.status, gs.exception_reason, gs.template_code) == ('Exception', 'no_template', None)
    assert sheet(db, 'EMP-049') is None                                       # C03 has not pressed Apply yet
    told = db.scalars(select(Notification).where(Notification.event_code == 'NO_TEMPLATE')).all()
    assert any('EMP-068' in n.body for n in told)
