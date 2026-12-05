"""INC-7a extension of the Year-End self rating and the lock at the due date (brief INC-07 "INC-7a" AC-a6, AC-a7, AC-a9):
TS-18.1 (without the score 5.634 → 3A, INC-7b), BR-34.1, DR-30, PM-23, PM-24, statuses.yaml date_self_due_passed,
YE_SELF_REMINDER."""
import datetime as dt

import pytest
from inc7a_helpers import (
    CAHR_C01,
    CHR_004,
    EMP_022,
    GS_022,
    L1_020,
    block,
    extend,
    go,
    kpis,
    lines,
    login,
    open_year_end,
    put_self,
    sheet,
    told,
)
from sqlalchemy import select

from app.data.system_tables import AuditLog


@pytest.mark.br('BR-34.1')
@pytest.mark.req('PM-23', 'DR-30')
def test_ts18_1_campus_hr_extends_twice_within_five_working_days(client, db):
    open_year_end(db, dt.date(2026, 10, 28))
    hr = login(client, CAHR_C01)
    first = extend(client, hr, GS_022, '2026-11-04')
    assert first.status_code == 200, first.text
    second = extend(client, hr, GS_022, '2026-11-06', 'Bổ sung minh chứng dự giờ')
    assert second.status_code == 200, second.text
    too_far = extend(client, hr, GS_022, '2026-11-09')
    assert too_far.status_code == 409 and too_far.json()['code'] == 'BR-34.1' and '06/11/2026' in too_far.json()['message']
    no_reason = extend(client, hr, GS_022, '2026-11-05', reason='  ')
    assert no_reason.status_code == 409
    gs = sheet(db, 'EMP-022')
    assert (gs.self_due_date, gs.self_ext_by, gs.self_ext_reason) == (dt.date(2026, 11, 6), 'EMP-027', 'Bổ sung minh chứng dự giờ')
    history = db.scalars(select(AuditLog.reason).where(AuditLog.entity_key == GS_022, AuditLog.event == 'extend_ye_self')
                         .order_by(AuditLog.id)).all()
    assert len(history) == 2 and '04/11/2026' in history[0] and '06/11/2026' in history[1]
    ye = block(client, login(client, EMP_022))['ye']
    got = (ye['self_due'], ye['base_due'], ye['last_due'], ye['extended'], ye['ext_days_used'])
    assert got == ('2026-11-06', '2026-10-31', '2026-11-06', True, 5)


@pytest.mark.req('DR-29@INC-7')
def test_ts18_1_goal_sheets_of_campus_hr_are_extended_by_corporate_hr(client, db):
    open_year_end(db, dt.date(2026, 10, 28))
    hr, chr_ = login(client, CAHR_C01), login(client, CHR_004)
    assert extend(client, hr, 'GS-2026-027', '2026-11-03').status_code == 403      # his own goal sheet: Employee right only
    assert extend(client, hr, 'GS-2026-074', '2026-11-03').status_code == 403      # another Campus HR (BR-36.9)
    assert extend(client, chr_, 'GS-2026-027', '2026-11-03').status_code == 200
    assert extend(client, chr_, 'GS-2026-074', '2026-11-03').status_code == 200
    r = extend(client, chr_, GS_022, '2026-11-03')
    assert r.status_code == 409 and r.json()['code'] == 'PM-23'                     # a teacher: the Campus HR extends
    assert extend(client, login(client, L1_020), GS_022, '2026-11-03').status_code == 403
    detail = client.get(f'/api/goal-sheets/{GS_022}', headers=hr).json()
    assert 'extend_ye_self' in detail['allowed_actions']


@pytest.mark.req('PM-24', 'TR-goal_sheet.date_self_due_passed>ye_self_missing')     # BR-34.2: the L1 part and 5.634 → 3A are INC-7b
def test_ts18_1_due_date_passed_locks_with_5b(client, db):
    open_year_end(db, dt.date(2026, 10, 28))
    hr, me = login(client, CAHR_C01), login(client, EMP_022)
    assert extend(client, hr, GS_022, '2026-11-04').status_code == 200
    b = block(client, me)
    assert put_self(client, me, GS_022, [{'kpi_code': 'ACA-01', 'achievement': 80, 'level': '3A'},
                                         {'kpi_code': 'COM-02', 'achievement': 90}], b['revision']).status_code == 200
    go(db, dt.date(2026, 11, 1))
    db.expire_all()
    assert sheet(db, 'EMP-021').status == 'YE Self-Missing'                        # not extended: locked on 01/11
    assert sheet(db, 'EMP-022').status == 'MY Completed'                           # extended to 04/11
    late = extend(client, hr, 'GS-2026-021', '2026-11-03')
    assert late.status_code == 409                                                  # the due date already passed
    go(db, dt.date(2026, 11, 5))
    db.expire_all()
    gs = sheet(db, 'EMP-022')
    assert (gs.status, gs.self_missing) == ('YE Self-Missing', 'Y')
    got = lines(db, gs)
    assert {x.ye_self_level for x in got.values()} == {'5B'}
    assert got['ACA-01'].ye_self_achievement == 80                                 # the draft stays, locked
    assert got['COM-02'].ye_l1_achievement is None                                 # L1 box left empty (BR-18.2)
    mine = block(client, me)
    assert 'save_self' not in mine['allowed_actions'] and kpis(mine)['ACA-01']['self']['achievement'] == 80
    assert mine['ye']['self_missing'] is True
    l1 = block(client, login(client, L1_020))
    seen = kpis(l1)['ACA-01']['self']
    assert (seen['level'], seen['achievement'], seen['note']) == ('5B', None, None)   # 5B, never the draft
    before = gs.revision
    go(db, dt.date(2026, 11, 6))                                                    # runs again: nothing changes
    db.expire_all()
    assert sheet(db, 'EMP-022').revision == before


def test_self_reminder_follows_the_due_date_of_each_person(client, db):
    open_year_end(db, dt.date(2026, 10, 27))
    assert extend(client, login(client, CAHR_C01), GS_022, '2026-11-04').status_code == 200
    go(db, dt.date(2026, 10, 28))                                                   # 31/10 - 3
    first = {n.recipient_emp for n in told(db, 'YE_SELF_REMINDER')}
    assert 'EMP-021' in first and 'EMP-022' not in first
    go(db, dt.date(2026, 11, 1))                                                    # 04/11 - 3
    assert [n.recipient_emp for n in told(db, 'YE_SELF_REMINDER') if n.biz_date == dt.date(2026, 11, 1)] == ['EMP-022']


def test_extension_on_a_reminder_day_of_the_new_date_reminds_at_once(client, db):
    """G4.7a F4: the reminder job of the day already ran with the old date; extending on 03/11 to 06/11 (06/11 − 3) sends the
    reminder now, once; extending on a day that is not a reminder day of the new date sends nothing."""
    open_year_end(db, dt.date(2026, 10, 29))
    hr = login(client, CAHR_C01)
    assert extend(client, hr, GS_022, '2026-11-04').status_code == 200            # 29/10: neither 04/11 − 3 nor 04/11
    mine = lambda: [n.biz_date for n in told(db, 'YE_SELF_REMINDER') if n.recipient_emp == 'EMP-022' and n.biz_date >= dt.date(2026, 10, 29)]  # noqa: E731
    assert mine() == []
    go(db, dt.date(2026, 11, 3))
    assert extend(client, hr, GS_022, '2026-11-06').status_code == 200
    assert mine() == [dt.date(2026, 11, 1), dt.date(2026, 11, 3)]                  # 04/11 − 3 by the job, 06/11 − 3 at the extension
