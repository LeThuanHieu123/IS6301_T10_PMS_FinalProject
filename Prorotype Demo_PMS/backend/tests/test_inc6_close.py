"""INC-6 Mid-Year close and reminders (brief INC-06 AC-6, AC-10): TS-31.1, BR-43.1, BR-43.3, BR-43.4, BR-43.6, BR-33.2,
PM-25, statuses.yaml date_my_close, BR-32.5 (Mid-Year notifications)."""
import datetime as dt

import pytest
from inc6_helpers import CHR_004, EMP_038, block, comment, go, kpis, lines, login, open_mid_year, put_side, sheet, told
from sqlalchemy import select

from app.data.config_tables import NotificationSetting
from app.data.goal_tables import GoalSheet
from app.data.system_tables import AuditLog
from app.scenarios.inc6_midyear import ts31


@pytest.mark.ts('TS-31.1')
@pytest.mark.br('BR-43.3', 'BR-43.4', 'BR-43.6', 'BR-33.2')
@pytest.mark.req('PM-25', 'TR-goal_sheet.date_my_close>my_completed')
def test_ts31_1_the_system_closes_mid_year(client, db):
    ts31(db)                                       # EMP-040 self 25/07, L1 30/07; EMP-038 never; EMP-048 still Assigned
    assert sheet(db, 'EMP-040').status == 'MY Manager-Rated' and sheet(db, 'EMP-048').status == 'Assigned'
    goals_048 = {k: (x.kra_weight, x.weight_in_kra, x.target) for k, x in lines(db, sheet(db, 'EMP-048')).items()}
    go(db, dt.date(2026, 8, 1))
    s038, s040, s048 = sheet(db, 'EMP-038'), sheet(db, 'EMP-040'), sheet(db, 'EMP-048')
    assert (s038.status, s038.my_incomplete) == ('MY Completed', 'Y')                    # no self rating
    assert (s040.status, s040.my_incomplete) == ('MY Completed', 'N')
    assert (s048.status, s048.my_incomplete, s048.goal_submitted_by) == ('MY Completed', 'Y', 'SYS')
    assert {k: (x.kra_weight, x.weight_in_kra, x.target) for k, x in lines(db, s048).items()} == goals_048   # goals as given
    audit = db.scalar(select(AuditLog).where(AuditLog.entity_key == s048.goal_sheet_id, AuditLog.event == 'date_my_close'))
    assert (audit.from_status, audit.actor_role) == ('Assigned', 'SYS') and 'Hệ thống nộp thay' in audit.reason
    shown = client.get(f'/api/goal-sheets/{s048.goal_sheet_id}', headers=login(client, CHR_004)).json()
    assert shown['submitted_by'] == 'Hệ thống nộp thay'                                    # menu 3 tab Thông tin
    all26 = list(db.scalars(select(GoalSheet).where(GoalSheet.cycle_code == 'CYC-2026')))
    assert {g.status for g in all26} == {'MY Completed'} and len(all26) == 43
    assert all(g.ye_self_score is None and g.pre_norm_score is None for g in all26)         # Mid-Year never scores
    h = login(client, EMP_038)
    b = block(client, h, s038.goal_sheet_id)
    assert b['blocked']['save_self'].startswith('Mid-Year đã đóng ngày 31/07/2026') and b['my_incomplete']
    assert put_side(client, h, s038.goal_sheet_id, 'Employee', [], b['revision']).status_code == 409
    assert b['banner'] == 'Mid-Year đã đóng ngày 31/07/2026 · Comment mở tới hết 30/09/2026'
    go(db, dt.date(2026, 9, 30))
    assert comment(client, h, s038.goal_sheet_id, 'Em bổ sung kết quả nửa năm đầu.').status_code == 200
    n = len(list(db.scalars(select(AuditLog).where(AuditLog.event == 'date_my_close'))))
    go(db, dt.date(2026, 10, 2))
    assert len(list(db.scalars(select(AuditLog).where(AuditLog.event == 'date_my_close')))) == n          # runs once


@pytest.mark.br('BR-43.1', 'BR-32.5')
def test_mid_year_reminders_follow_8_4_and_stop_at_the_close(client, db):
    open_mid_year(db, dt.date(2026, 6, 16))
    go(db, dt.date(2026, 6, 17))                                                   # 20/06 - 3
    assert {n.recipient_emp for n in told(db, 'MY_SELF_REMINDER')} >= {'EMP-022', 'EMP-031', 'EMP-039'}
    assert told(db, 'MY_SELF_REMINDER')[0].body.endswith('Vẫn Submit được tới hết 31/07/2026.')
    days = sorted({n.biz_date for n in told(db, 'MY_SELF_REMINDER')})
    go(db, dt.date(2026, 7, 12))                                                   # 15/07 - 3; nobody self-rated: no L1 waits
    assert told(db, 'MY_L1_REMINDER') == []
    go(db, dt.date(2026, 8, 20))
    days = sorted({n.biz_date for n in told(db, 'MY_SELF_REMINDER')})
    assert days == [dt.date(2026, 6, 17), dt.date(2026, 6, 20), dt.date(2026, 6, 27), dt.date(2026, 7, 4)]
    off = db.get(NotificationSetting, 'MY_SELF_REMINDER')
    assert off.offset_days == [-3, 0, 7, 14]


def test_l1_reminder_counts_people_waiting(client, db):
    from inc6_helpers import EMP_022, rate, submit_goals
    open_mid_year(db, dt.date(2026, 7, 1))
    submit_goals(db, 'EMP-022')
    rate(client, login(client, EMP_022), 'GS-2026-022', 'Employee')
    go(db, dt.date(2026, 7, 12))
    got = told(db, 'MY_L1_REMINDER')
    assert [(n.recipient_emp, n.biz_date) for n in got] == [('EMP-020', dt.date(2026, 7, 12))]
    assert 'còn 1 nhân viên chờ bạn đánh giá Mid-Year' in got[0].body
    assert kpis(block(client, login(client, CHR_004), 'GS-2026-022'))['ACA-01']['l1'] is None


@pytest.mark.br('BR-43.3')
def test_an_exception_goal_sheet_stays_exception_at_the_close(client, db):
    """Review G4.6 F2: TS-08 data (EMP-047 Senior Teacher C03 in two templates → Exception "trùng template"); nobody
    gives it again by 31/07, so on 01/08 it stays Exception: no MY Completed, no flag, no History line of the close."""
    from inc5_helpers import CAHR_C03, apply_all_new
    from test_inc5_assign import JAN14, _ts08_data

    from app.scenarios.inc3_library import publish_2026
    publish_2026(db)
    _ts08_data(client)
    go(db, JAN14)
    apply_all_new(client, login(client, CAHR_C03), 'C03')
    assert sheet(db, 'EMP-047').status == 'Exception'
    go(db, dt.date(2026, 8, 1))
    gs = sheet(db, 'EMP-047')
    assert (gs.status, gs.my_incomplete, gs.goal_submitted_by) == ('Exception', 'N', None)
    assert db.scalar(select(AuditLog).where(AuditLog.entity_key == gs.goal_sheet_id, AuditLog.event == 'date_my_close')) is None
    assert sheet(db, 'EMP-048').status == 'MY Completed'                                  # the others of C03 are closed


@pytest.mark.br('BR-43.1')
def test_no_mid_year_reminder_after_the_close_even_with_a_late_schedule(client, db):
    """Review G4.6 F3 (AC-10): Corporate HR may set a reminder day after 31/07 in 8.4 (here 15/07 + 20 = 04/08); nothing
    is sent after the close."""
    from inc6_helpers import EMP_022, rate, submit_goals
    open_mid_year(db, dt.date(2026, 7, 1))
    db.get(NotificationSetting, 'MY_L1_REMINDER').offset_days = [-3, 0, 7, 20]
    db.get(NotificationSetting, 'MY_SELF_REMINDER').offset_days = [0, 7, 14, 45]          # 20/06 + 45 = 04/08
    submit_goals(db, 'EMP-022')
    rate(client, login(client, EMP_022), 'GS-2026-022', 'Employee')                     # EMP-020 still has to rate
    go(db, dt.date(2026, 8, 5))
    l1_days = sorted({n.biz_date for n in told(db, 'MY_L1_REMINDER')})
    assert l1_days == [dt.date(2026, 7, 12), dt.date(2026, 7, 15), dt.date(2026, 7, 22)]
    assert all(n.biz_date <= dt.date(2026, 7, 31) for n in told(db, 'MY_SELF_REMINDER'))
