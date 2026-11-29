"""CR-020 / CR-021 (decision 0022, docs v19), the goals: one Apply at menu 2.2 gives goals across the campus (menu 3 has
no Apply); a person whose template is not Applied yet is "Chưa giao"; "chưa có template" tells Corporate HR and the
Campus HR; Giao lại template for several rows; Nhắc nộp mục tiêu (CR-021). The menu 2.2 part is in
test_inc4_cr020_campus_cycle.py."""
import datetime as dt

import pytest
from conftest import login
from inc5_helpers import (
    CAHR_C03,
    CAHR_C05,
    CHR_004,
    apply_template,
    go,
    listing,
    people_of,
    reapply_2026,
    redesignate,
    sheet,
    told,
)
from sqlalchemy import select

from app.data.goal_tables import GoalSheet
from app.scenarios.inc3_library import publish_2026
from app.scenarios.inc4_campus import campus_2026
from app.services.access.hr_people import campus_hr, corporate_hr_for_campus

JAN14 = dt.date(2026, 1, 14)


@pytest.mark.br('BR-39.10', 'BR-13.1', 'BR-39.5')
@pytest.mark.req('TR-goal_sheet.auto_assign_goal>assigned', 'PM-13')
def test_cr020_apply_at_2_2_gives_goals_and_a_template_not_applied_waits(client, db):
    """decision 0022 B1: 14/01 C03 presses Apply on TPL-TCH only: its teachers get goals at once; the people of TPL-NAS
    (still New at C03) get nothing yet, no Exception, nobody told, menu 3 shows them "Chưa giao"; Apply TPL-NAS gives them."""
    publish_2026(db)
    go(db, JAN14)
    h = login(client, CAHR_C03)
    teachers, nas = people_of(db, 'C03', 'TPL-TCH'), people_of(db, 'C03', 'TPL-NAS')
    other = nas[0]                                    # EMP-050 (Campus HR C03, DES-HRE): sees his own row "Của tôi" (BR-36.9)
    chk = apply_template(client, h, 'TPL-TCH', 'C03', check=True).json()
    assert chk['status_after'] == 'Applied' and chk['assign']['assign'] == [{'template_code': 'TPL-TCH', 'count': len(teachers)}]
    assert chk['assign']['not_applied'] > 0 and chk['assign']['multiple'] == [] and chk['assign']['goal_due'] == '2026-02-28'
    assert db.scalar(select(GoalSheet).where(GoalSheet.cycle_code == 'CYC-2026', GoalSheet.calibration_pool == 'C03')) is None
    assert apply_template(client, h, 'TPL-TCH', 'C03').status_code == 200
    assert {sheet(db, e).status for e in teachers} == {'Assigned'}
    assert all(sheet(db, e) is None for e in nas)
    assert told(db, 'NO_TEMPLATE') == []
    rows = {r['emp_code']: r for r in listing(client, h)['rows']}
    waiting = rows[other]
    assert (waiting['goal_sheet_id'], waiting['assign_result'], waiting['card'], waiting['status']) == (None, 'Chưa giao', 'pending', None)
    assert 'TPL-NAS chưa Apply ở C03' in waiting['exception_note']
    assert rows[teachers[0]]['card'] == 'assigned' and rows[teachers[0]]['category'] == 'Academic'
    assert apply_template(client, h, 'TPL-NAS', 'C03').status_code == 200
    assert {sheet(db, e).status for e in nas} == {'Assigned'}


@pytest.mark.ts('TS-08.1')
@pytest.mark.br('BR-14.2')
@pytest.mark.req('TR-goal_sheet.auto_assign_goal>exception')
def test_cr020_no_template_tells_corporate_hr_and_the_campus_hr(client, db):
    """decision 0022 B4: DES-AST taken out of TPL-AST; C05 presses Apply: EMP-068 is "chưa có template" and both the
    Corporate HR in charge of C05 and the Campus HR of C05 are told."""
    publish_2026(db)
    redesignate(client, login(client, CHR_004), 'TPL-AST', remove=('DES-AST',))
    go(db, JAN14)
    h = login(client, CAHR_C05)
    chk = apply_template(client, h, 'TPL-TCH', 'C05', check=True).json()
    assert [p['emp_code'] for p in chk['assign']['no_template']] == ['EMP-068']
    apply_template(client, h, 'TPL-TCH', 'C05')
    assert (sheet(db, 'EMP-068').status, sheet(db, 'EMP-068').exception_reason) == ('Exception', 'no_template')
    sent_to = {n.recipient_emp for n in told(db, 'NO_TEMPLATE') if 'EMP-068' in n.body}
    assert sent_to == set(corporate_hr_for_campus(db, 'C05')) | set(campus_hr(db, 'C05'))


@pytest.mark.br('BR-14.1')
@pytest.mark.req('TR-goal_sheet.manual_reassign_goal>assigned', 'PM-16')
def test_cr020_duplicate_is_warned_and_several_rows_are_given_again_at_once(client, db):
    """decision 0022 B1, B3: DES-SRT in TPL-SRT and TPL-TCH; the Apply box warns, EMP-047 is "trùng template"; Giao lại
    template needs TPL-SRT Applied at C03 first, then gives it from the menu 3 list."""
    publish_2026(db)
    redesignate(client, login(client, CHR_004), 'TPL-TCH', add=('DES-SRT',))
    go(db, JAN14)
    h = login(client, CAHR_C03)
    assert [p['emp_code'] for p in apply_template(client, h, 'TPL-TCH', 'C03', check=True).json()['assign']['multiple']] == ['EMP-047']
    apply_template(client, h, 'TPL-TCH', 'C03')
    gs = sheet(db, 'EMP-047')
    assert (gs.status, gs.exception_reason) == ('Exception', 'multiple_templates')
    row = next(r for r in listing(client, h)['rows'] if r['emp_code'] == 'EMP-047')
    assert row['candidates'] == ['TPL-SRT', 'TPL-TCH'] and 'reassign' in row['allowed_actions'] and row['card'] == 'pending'
    assert row['revision'] == gs.revision                                  # the list carries it for the bulk action (DR-05)
    body = {'sheets': [{'goal_sheet_id': row['goal_sheet_id'], 'revision': row['revision']}], 'template_code': 'TPL-SRT'}
    early = client.post('/api/goal-sheets/reassign', json=body, headers=h)
    assert early.status_code == 409 and 'chưa Apply' in early.text
    apply_template(client, h, 'TPL-SRT', 'C03')
    assert sheet(db, 'EMP-047').status == 'Exception'                      # still two templates: the Campus HR picks
    done = client.post('/api/goal-sheets/reassign', json=body, headers=h)
    assert done.status_code == 200, done.text
    assert (sheet(db, 'EMP-047').status, sheet(db, 'EMP-047').template_code) == ('Assigned', 'TPL-SRT')


@pytest.mark.req('PM-13')
def test_cr020_menu_3_has_noapply_template(client, db):
    campus_2026(db)
    h = login(client, CAHR_C03)
    assert client.post('/api/goal-sheets/apply', json={'cycle': 'CYC-2026'}, headers=h).status_code in (404, 405)
    out = listing(client, h)
    assert 'apply' not in out and out['cycle'] == 'CYC-2026'


@pytest.mark.br('BR-13.2')
def test_cr021_goal_submit_reminder_until_re_applied(client, db):
    """CR-021: EMP-022 (hạn 28/02, never submits) is reminded on 25/02, 28/02, 07/03, 14/03; EMP-031 the same until TPL-NAS
    v2 is Applied on 15/03, then RESUBMIT_OVERDUE instead (23/03, 25/03), never both."""
    reapply_2026(db)
    go(db, dt.date(2026, 4, 1))
    days = lambda emp, code: [n.biz_date for n in told(db, code) if n.recipient_emp == emp]  # noqa: E731
    marks = [dt.date(2026, 2, 25), dt.date(2026, 2, 28), dt.date(2026, 3, 7), dt.date(2026, 3, 14)]
    assert days('EMP-022', 'GOAL_SUBMIT_REMINDER') == marks
    assert days('EMP-031', 'GOAL_SUBMIT_REMINDER') == marks
    assert days('EMP-031', 'RESUBMIT_OVERDUE') == [dt.date(2026, 3, 23), dt.date(2026, 3, 25)]
