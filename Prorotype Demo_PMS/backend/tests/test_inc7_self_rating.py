"""INC-7a SP7 self rating Year-End, employee side (brief INC-07 "INC-7a" AC-a1 - AC-a3): TS-10.1, TS-11.1, TS-36.3, TS-05.2,
TS-31.2; the window (01/10 .. the person's due date), Lưu nháp, Submit, the lock, the L1 box filled for Manual KPIs."""
import datetime as dt

import pytest
from inc7a_helpers import (
    EMP_022,
    EMP_023,
    EMP_038,
    EMP_040,
    GS_022,
    L1_020,
    block,
    feed,
    fill_summary,
    go,
    kpis,
    lines,
    login,
    open_year_end,
    put_self,
    rate_self,
    rows_from,
    sheet,
    suggest,
    told,
)


@pytest.mark.ts('TS-10.1', 'TS-36.3')
@pytest.mark.br('BR-17.1', 'BR-17.5@INC-7', 'BR-32.6', 'BR-37.1')
@pytest.mark.req('PM-18@INC-7', 'PM-29', 'TR-goal_sheet.submit_ye_self>ye_self_rated')
def test_ts10_1_employee_self_rates_year_end_with_the_lms_number(client, db):
    open_year_end(db)
    me = login(client, EMP_022)
    assert feed(client, me, GS_022, 'COM-03', 36) == {'self': 1, 'l1': 1}      # LMS → both Year-End boxes (BR-18.1)
    b = block(client, me)
    assert (b['phase'], b['viewer'], b['status']) == ('YE', 'EMP', 'MY Completed')
    assert b['comments'] == [] and b['summary']['l1'] is None                    # no Employee ↔ L1 talk at Year-End (BR-37.1)
    com03 = kpis(b)['COM-03']
    assert com03['l1'] is None                                                   # "Hiện sau khi công bố" (BR-36.1, BR-36.7)
    assert (com03['self']['achievement'], com03['self']['progress'], com03['self']['suggested']) == (36.0, 120.0, '1B')
    assert com03['self']['milestone'] is None                                    # Year-End: full-year target, cumulative too (BR-17.5)
    com02 = suggest(client, me, GS_022, 'COM-02', 95).json()
    assert (com02['progress'], com02['suggested']) == (100.0, '3A')
    rows = rows_from(client, me, b, typed={'COM-02': 95}, picks={'COM-02': ('2B', None)})
    bad = put_self(client, me, GS_022, rows, b['revision'], submit=True)
    assert bad.status_code == 409 and bad.json()['code'] == 'DR-18' and 'COM-02' in bad.json()['fields']
    rows = rows_from(client, me, block(client, me), typed={'COM-02': 95})
    fill_summary(client, me, GS_022, 'Employee')                                 # BR-47.5
    out = put_self(client, me, GS_022, rows, block(client, me)['revision'], submit=True)
    assert out.status_code == 200, out.text
    out = out.json()
    assert out['status'] == 'YE Self-Rated' and out['self_side']['submitted_at'].startswith('2026-10-01')
    assert 'save_self' not in out['allowed_actions'] and 'save_self' in out['blocked']
    assert [n.recipient_emp for n in told(db, 'YE_SELF_SUBMITTED')] == ['EMP-020']
    got = lines(db, sheet(db, 'EMP-022'))
    assert (got['COM-02'].ye_self_achievement, got['COM-02'].ye_self_level) == (95, '3A')
    assert got['COM-02'].ye_l1_achievement == 95                                 # Manual: L1 box filled (BR-18.2)
    assert got['COM-03'].ye_l1_achievement == 36                                 # Automation: the sync filled it (BR-18.1)
    assert got['COM-02'].my_self_achievement is None                             # Mid-Year boxes are separate (BR-17.3)


@pytest.mark.ts('TS-11.1')
@pytest.mark.br('BR-08.3')
def test_ts11_1_default_rubric_borders_at_year_end(client, db):
    open_year_end(db)
    me = login(client, EMP_022)
    assert kpis(block(client, me))['COM-02']['rubric_status'] == 'Default'
    got = [suggest(client, me, GS_022, 'COM-02', v).json() for v in (95, 95.475, 123.5)]
    assert [(x['progress'], x['suggested']) for x in got] == [(100.0, '3A'), (100.5, '2B'), (130.0, '1A')]


@pytest.mark.ts('TS-05.2')
@pytest.mark.req('DR-27')
def test_ts05_2_a_level_switched_off_cannot_be_picked(client, db):
    open_year_end(db)
    me = login(client, EMP_023)
    gs = 'GS-2026-023'
    b = block(client, me, gs)
    assert '1A' not in kpis(b)['ACA-02']['levels']
    r = put_self(client, me, gs, [{'kpi_code': 'ACA-02', 'achievement': 200, 'level': '1A', 'note': 'Vượt xa mục tiêu'}], b['revision'])
    assert r.status_code == 409 and 'DR-27' in r.json()['fields']['ACA-02']
    assert suggest(client, me, gs, 'ACA-02', 200).json()['suggested'] == '1B'    # 1A off: its range goes to the next level on


@pytest.mark.ts('TS-31.2')
@pytest.mark.br('BR-43.5')
def test_ts31_2_flag_mid_year_incomplete_does_not_block_year_end(client, db):
    open_year_end(db)
    for user, emp in ((EMP_038, 'EMP-038'), (EMP_040, 'EMP-040')):
        gs = sheet(db, emp)
        assert gs.my_incomplete == 'Y'
        out = rate_self(client, login(client, user), gs.goal_sheet_id)
        assert out['status'] == 'YE Self-Rated' and out['my_incomplete'] is True


@pytest.mark.req('DR-21@INC-7', 'PM-10@INC-7')
def test_window_opens_on_year_end_and_closes_after_the_due_date(client, db):
    open_year_end(db, dt.date(2026, 9, 30))
    me = login(client, EMP_022)
    b = block(client, me)
    assert 'save_self' not in b['allowed_actions'] and '01/10/2026' in b['blocked']['save_self']
    assert put_self(client, me, GS_022, [], b['revision']).status_code == 409
    go(db, dt.date(2026, 10, 31))                                                # the last day (Saturday) is still open
    b = block(client, me)
    assert 'save_self' in b['allowed_actions'] and b['ye']['self_due'] == '2026-10-31'
    assert b['ye']['self_weight'] == 30 and b['ye']['l1_weight'] == 70           # POL-2026 30 : 70 (PM-10, BR-33.1)
    assert block(client, login(client, L1_020))['ye']['l1_weight'] == 70       # PM-10: the L1 reads it too (R/team)
    go(db, dt.date(2026, 11, 1))                                                 # 31/10 is a date of the BR: locked the day after
    assert 'save_self' not in block(client, me)['allowed_actions']


@pytest.mark.req('DR-11')
def test_submitted_self_rating_is_locked_and_the_l1_cannot_change_it(client, db):
    open_year_end(db)
    me = login(client, EMP_022)
    b = block(client, me)
    stale = b['revision']
    put_self(client, me, GS_022, [{'kpi_code': 'ACA-01', 'achievement': 80, 'level': '3A'}], stale)
    again = put_self(client, me, GS_022, [{'kpi_code': 'ACA-01', 'achievement': 81}], stale)
    assert again.status_code == 409 and again.json()['code'] == 'DR-05'
    rate_self(client, me)
    late = put_self(client, me, GS_022, [{'kpi_code': 'ACA-01', 'achievement': 70}], block(client, me)['revision'])
    assert late.status_code == 409
    l1 = login(client, L1_020)
    r = put_self(client, l1, GS_022, [{'kpi_code': 'ACA-01', 'achievement': 70}], block(client, l1)['revision'])
    assert r.status_code == 403
    assert lines(db, sheet(db, 'EMP-022'))['ACA-01'].ye_self_achievement == 80


def test_submit_needs_an_achievement_and_a_level_on_every_kpi(client, db):
    """BR-19.1 (vế nhân viên): a KPI without a level or a number blocks the Submit, named in `fields` (G4.7a F2)."""
    open_year_end(db)
    me = login(client, EMP_022)
    b = fill_summary(client, me, GS_022, 'Employee')                             # BR-47.5: only the KPI gaps are left
    rows = rows_from(client, me, b)
    gap = [dict(r, level=None) if r['kpi_code'] == 'ACA-01' else dict(r, achievement=None) if r['kpi_code'] == 'VB-01' else r for r in rows]
    r = put_self(client, me, GS_022, gap, b['revision'], submit=True)
    assert r.status_code == 409 and r.json()['code'] == 'BR-19.1'
    assert set(r.json()['fields']) == {'ACA-01', 'VB-01'}
    assert sheet(db, 'EMP-022').status == 'MY Completed'


@pytest.mark.req('PM-29')
def test_year_end_sync_keeps_typed_and_submitted_boxes(client, db):
    """BR-18.1: the Year-End sync never overwrites a box the employee typed or a self rating already submitted, and waits
    for the Year-End of the cycle (G4.7a F3)."""
    open_year_end(db, dt.date(2026, 9, 30))
    me = login(client, EMP_022)
    assert feed(client, me, GS_022, 'COM-03', 20) == {'self': 0, 'l1': 0}       # cycle still in Mid-Year: nothing written
    go(db, dt.date(2026, 10, 1))
    assert feed(client, me, GS_022, 'COM-03', 21) == {'self': 1, 'l1': 1}
    b = block(client, me)
    put_self(client, me, GS_022, [{'kpi_code': 'COM-03', 'achievement': 25}], b['revision'])
    assert feed(client, me, GS_022, 'COM-03', 30) == {'self': 0, 'l1': 1}       # the employee typed 25: kept
    assert lines(db, sheet(db, 'EMP-022'))['COM-03'].ye_self_achievement == 25
    rate_self(client, me)
    assert feed(client, me, GS_022, 'COM-03', 33)['self'] == 0                  # submitted: the employee box is closed
    assert lines(db, sheet(db, 'EMP-022'))['COM-03'].ye_self_achievement == 25


def test_year_end_statuses_are_not_abbreviated_on_screen():
    """INC-7a (like decision 0027 B2 for "MY"): the screen never shows "YE"; the data keeps the names of statuses.yaml."""
    from app.core.status_label import label
    assert [label(s) for s in ('YE Self-Rated', 'YE Self-Missing', 'YE Manager-Rated', 'YE Manager-Missing')] == [
        'Year-End Self Rated', 'Year-End Self Missing', 'Year-End Manager Rated', 'Year-End Manager Missing']
