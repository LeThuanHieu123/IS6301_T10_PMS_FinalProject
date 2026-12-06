"""INC-7b L1 rating Year-End and the score on a real goal sheet (brief INC-07 "INC-7b" AC-b1 - AC-b4, AC-b10): window,
Achievement (Manager), suggestion, levels, nhận xét, Submit → Pre-Normalized with the score of Sample_Calculation, lock."""
import datetime as dt
from decimal import Decimal

import pytest
from inc7b_helpers import (
    CHR_004,
    EMP_022,
    EMP_023,
    GS_022,
    L1_020,
    block,
    fill_summary,
    go,
    kpis,
    l1_rows,
    lines,
    login,
    put_l1,
    rate_l1,
    sample_l1_rows,
    self_022,
    sheet,
    steps,
    suggest_l1,
    user,
    year_end_2026,
)
from sqlalchemy import select

from app.data.library_tables import Kpi
from app.data.system_tables import AuditLog
from app.scenarios.inc4_campus import requests_2026
from app.scenarios.inc5_goal import submit_as_employee
from app.scenarios.inc7a_yearend import ye_due_2026
from app.services.rating import progress


@pytest.mark.br('BR-44.1', 'BR-19.1')
@pytest.mark.req('TR-goal_sheet.submit_ye_l1>ye_manager_rated')
def test_the_l1_waits_for_the_self_rating(client, db):
    year_end_2026(db)
    l1 = login(client, L1_020)
    b = block(client, l1)
    assert b['viewer'] == 'L1' and 'save_l1' not in b['allowed_actions']
    assert 'Chờ nhân viên Submit' in b['blocked']['save_l1'] and b['banner_kind'] == 'waiting'
    assert put_l1(client, l1, GS_022, [], b['revision']).status_code == 409


@pytest.mark.ts('TS-10.2')
@pytest.mark.br('BR-17.2', 'BR-17.3@INC-7', 'BR-18.1', 'BR-18.2', 'BR-18.3', 'BR-17.4')
@pytest.mark.req('DR-18', 'DR-22', 'PM-28@INC-7', 'PM-21')
def test_ts10_2_l1_edits_com02_and_picks_3b_with_a_note(client, db):
    year_end_2026(db, dt.date(2026, 10, 30))
    self_022(db)
    l1 = login(client, L1_020)
    b = block(client, l1)
    k = kpis(b)
    assert 'save_l1' in b['allowed_actions'] and b['banner_kind'] == 'deadlines' and '15/12/2026' in b['banner']
    assert k['COM-03']['l1']['achievement'] == 36 and k['COM-03']['l1']['suggested'] == '1B'          # synced (BR-18.1)
    assert k['COM-02']['l1']['achievement'] == 95 and not k['COM-02']['l1']['edited']                 # prefilled (BR-18.2)
    assert k['COM-02']['self']['level'] == '3A' and k['COM-02']['bar']['source'] == 'l1'               # BR-17.4
    assert suggest_l1(client, l1, GS_022, 'COM-02', 90).json()['suggested'] == '4A'                   # 90 ÷ 95 = 94.74%
    rows = l1_rows(client, l1, b, typed={'COM-02': 90}, picks={'COM-02': ('3B', None)})
    r = put_l1(client, l1, GS_022, rows, b['revision'], submit=True)
    assert r.status_code == 409 and r.json()['code'] == 'DR-18' and 'COM-02' in r.json()['fields']
    for x in rows:
        if x['kpi_code'] == 'COM-02':
            x['note'] = 'L1 đổi từ 4A lên 3B: 2 khiếu nại trễ do lỗi hệ thống email, không do giáo viên'
    saved = put_l1(client, l1, GS_022, rows, block(client, l1)['revision'])
    assert saved.status_code == 200, saved.text
    c = kpis(saved.json())['COM-02']['l1']
    assert (c['achievement'], c['suggested'], c['level'], c['edited']) == (90, '4A', '3B', True)
    assert c['note'].startswith('L1 đổi từ 4A lên 3B')
    assert lines(db, sheet(db, 'EMP-022'))['COM-02'].ye_self_achievement == 95                        # employee box untouched


@pytest.mark.br('BR-20.2', 'BR-33.1', 'BR-32.3', 'BR-37.3', 'BR-19.1')
@pytest.mark.ts('TS-17.1')
@pytest.mark.req('TR-goal_sheet.calculate_score_pre_normalization>pre_normalized', 'PM-30@INC-7', 'PM-31', 'DR-12')
def test_submit_scores_cao_minh_quan_7758_and_locks(client, db):
    year_end_2026(db, dt.date(2026, 10, 30))
    self_022(db)
    go(db, dt.date(2026, 11, 20))
    l1 = login(client, L1_020)
    b = fill_summary(client, l1, GS_022, 'L1')                                   # BR-47.5: only the KPI gap is left
    gap = put_l1(client, l1, GS_022, sample_l1_rows()[:-1], b['revision'], submit=True)
    assert gap.status_code == 409 and gap.json()['code'] == 'BR-19.1' and set(gap.json()['fields']) == {'VB-04'}
    out = rate_l1(client, l1, rows=sample_l1_rows())
    gs = sheet(db, 'EMP-022')
    assert out['status'] == gs.status == 'Pre-Normalized' and gs.ye_l1_submitted_by == 'EMP-020'
    assert (gs.ye_self_score, gs.ye_l1_score, gs.pre_norm_score, gs.pre_norm_level) == \
        (Decimal('8.08'), Decimal('7.62'), Decimal('7.758'), '2A')
    assert lines(db, gs)['COM-02'].ye_kpi_score == Decimal('5.3') and lines(db, gs)['ACA-01'].ye_kpi_score == Decimal('8.3')
    s = out['score']
    assert (s['total'], s['level'], s['self_total'], s['l1_total'], s['self_weight'], s['l1_weight']) == (7.758, '2A', 8.08, 7.62, 30, 70)
    assert {k['kra_code']: (k['score'], k['level']) for k in s['kras']}['KRA-01'][1] == '2B'
    events = [a.event for a in db.scalars(select(AuditLog).where(AuditLog.entity_key == GS_022).order_by(AuditLog.id))]
    assert events[-2:] == ['submit_ye_l1', 'calculate_score_pre_normalization']
    assert 'save_l1' not in out['allowed_actions'] and 'rating đã khóa' in out['blocked']['save_l1']   # BR-37.3
    assert put_l1(client, l1, GS_022, sample_l1_rows(), out['revision']).status_code == 409
    hr = block(client, login(client, CHR_004))
    assert hr['score']['total'] == 7.758 and kpis(hr)['COM-02']['l1']['suggested'] == '4A'            # DR-12: both shown
    assert kpis(hr)['COM-02']['l1']['level'] == '3B'


@pytest.mark.br('BR-34.2', 'BR-43.5')
@pytest.mark.ts('TS-18.1')
def test_ts18_1_a_5b_self_still_gets_rated_5634(client, db):
    ye_due_2026(db)
    go(db, dt.date(2026, 11, 9))
    l1 = login(client, L1_020)
    b = block(client, l1)
    assert b['status'] == 'YE Self-Missing' and 'save_l1' in b['allowed_actions']
    assert {p['self']['level'] for p in kpis(b).values()} == {'5B'} and kpis(b)['ACA-01']['self']['achievement'] is None
    assert kpis(b)['COM-02']['l1']['achievement'] is None                                              # empty for the L1
    out = rate_l1(client, l1, rows=sample_l1_rows())
    assert (out['score']['total'], out['score']['level']) == (5.634, '3A')
    flagged = login(client, user(db, 'EMP-037'))                                                       # BR-43.5: EMP-038 has the flag
    assert sheet(db, 'EMP-038').my_incomplete == 'Y'
    assert rate_l1(client, flagged, 'GS-2026-038')['status'] == 'Pre-Normalized'


@pytest.mark.br('BR-09.2')
@pytest.mark.ts('TS-05.2')
@pytest.mark.req('DR-35')
def test_a_level_switched_off_is_refused_for_the_l1_too(client, db):
    year_end_2026(db, dt.date(2026, 10, 20))
    steps.rate_self(db, sheet(db, 'EMP-023'))
    l1 = login(client, L1_020)
    b = block(client, l1, 'GS-2026-023')
    assert '1A' not in kpis(b)['ACA-02']['levels']
    rows = l1_rows(client, l1, b, picks={'ACA-02': ('1A', 'Rất tốt')})
    r = put_l1(client, l1, 'GS-2026-023', rows, b['revision'])
    assert r.status_code == 409 and 'đã tắt' in r.json()['fields']['ACA-02']
    lower = {'progress_type': 'Percentage', 'direction': 'Lower', 'target': '5', 'cumulative': 'N',
             'rubric': lines(db, sheet(db, 'EMP-023'))['ACA-02'].rubric}     # a Lower KPI with this rubric, achievement 0
    assert progress.evaluate(lower, 'YE', Decimal(0))['suggested'] == '1B'                             # DR-35: highest level on
    assert client.get('/api/goal-sheets/GS-2026-023/year-end', headers=login(client, EMP_023)).json()['l1_side']['visible'] is False


@pytest.mark.br('BR-13.4@INC-7', 'BR-13.6')
def test_a_joiner_is_rated_at_year_end_on_the_full_year_target(client, db):
    requests_2026(db)
    go(db, dt.date(2026, 6, 15))
    hr = login(client, user(db, 'EMP-007'))
    assert client.post('/api/demo/hrms/changesets/teacher-a-c03', headers=hr).status_code == 200
    assert client.post('/api/accounts', json={'emp_code': 'EMP-080', 'manual_roles': [], 'campuses': []}, headers=hr).status_code == 200
    go(db, dt.date(2026, 6, 20))
    submit_as_employee(db, sheet(db, 'EMP-080'))
    go(db, dt.date(2026, 10, 5))                                    # Mid-Year closed 31/07 (flag), Year-End open 01/10
    steps.rate_self(db, sheet(db, 'EMP-080'))
    gs = sheet(db, 'EMP-080')
    assert all(x.target == db.get(Kpi, k).target for k, x in lines(db, gs).items())
    out = rate_l1(client, login(client, user(db, 'EMP-046')), gs.goal_sheet_id)
    assert out['status'] == 'Pre-Normalized' and out['score'] is not None and sheet(db, 'EMP-080').pre_norm_score is not None


@pytest.mark.br('BR-36.1', 'BR-36.7@INC-7')
@pytest.mark.req('VIS-4')
def test_the_employee_never_sees_the_l1_side_nor_the_score(client, db):
    year_end_2026(db, dt.date(2026, 10, 30))
    self_022(db)
    rate_l1(client, login(client, L1_020), rows=sample_l1_rows())
    me = block(client, login(client, EMP_022))
    assert me['l1_side']['visible'] is False and me['score'] is None and me['talk'] is None
    assert all(p['l1'] is None for p in kpis(me).values()) and me['summary']['l1'] is None
