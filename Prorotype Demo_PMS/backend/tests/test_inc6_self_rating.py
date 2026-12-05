"""INC-6 SP5 self rating Mid-Year (brief INC-06 AC-2): TS-36.1, BR-17.3 (two boxes), BR-43.1 (20/06 only reminds), PM-18,
PM-29@INC-6 (sync of Auto Rating KPIs), DR-21@INC-6 (only the close date blocks), statuses.yaml submit_my_self."""
import datetime as dt

import pytest
from inc6_helpers import (
    CAHR_C01,
    CHR_004,
    EMP_022,
    L1_020,
    block,
    fill_summary,
    go,
    kpis,
    lines,
    login,
    open_mid_year,
    put_side,
    rate,
    rows_from,
    sheet,
    submit_goals,
    suggest,
    told,
)

GS = 'GS-2026-022'


def _feed(client, h, kpi: str, value):
    r = client.post('/api/demo/achievements', json={'goal_sheet_id': GS, 'kpi_code': kpi, 'phase': 'MY', 'value': value}, headers=h)
    assert r.status_code == 200, r.text
    r = client.post('/api/demo/achievements/sync', json={'phase': 'MY'}, headers=h)
    assert r.status_code == 200, r.text
    return r.json()


@pytest.mark.ts('TS-36.1')
@pytest.mark.br('BR-17.3')
@pytest.mark.req('PM-18', 'PM-29@INC-6', 'TR-goal_sheet.submit_my_self>my_self_rated')
def test_ts36_1_employee_self_rates_with_the_lms_number(client, db):
    open_mid_year(db)
    submit_goals(db, 'EMP-022')
    me = login(client, EMP_022)
    assert _feed(client, me, 'COM-03', 15) == {'self': 1, 'l1': 1}                 # LMS → both boxes (BR-18.1)
    b = block(client, me, GS)
    com03 = kpis(b)['COM-03']
    assert b['viewer'] == 'EMP' and com03['l1'] is None                          # L1 column: "Hiện sau khi công bố"
    assert (com03['self']['achievement'], com03['self']['progress'], com03['self']['suggested']) == (15.0, 100.0, '3A')
    assert com03['self']['milestone'] == {'reached': True, 'year_pct': 50.0, 'base': 15.0}
    aca = suggest(client, me, GS, 'Employee', 'ACA-01', 80).json()
    assert (aca['progress'], aca['suggested'], aca['milestone']) == (100.0, '3A', None)
    draft = put_side(client, me, GS, 'Employee', [{'kpi_code': 'ACA-01', 'achievement': 80, 'level': '3A'}], b['revision'])
    assert draft.status_code == 200 and draft.json()['status'] == 'Goal Submitted'   # Lưu nháp: nothing required
    out = rate(client, me, GS, 'Employee', typed={'ACA-01': 80})
    assert out['status'] == 'MY Self-Rated' and out['self_side']['submitted_at'].startswith('2026-06-01')
    assert 'save_self' not in out['allowed_actions'] and out['blocked']['save_self'].startswith('Đã Submit tự đánh giá')
    assert [n.recipient_emp for n in told(db, 'MY_SELF_SUBMITTED')] == ['EMP-020']
    got = lines(db, sheet(db, 'EMP-022'))
    assert (got['ACA-01'].my_self_achievement, got['ACA-01'].my_self_level) == (80, '3A')
    assert got['ACA-01'].my_l1_achievement == 80 and got['COM-03'].my_l1_achievement == 15    # BR-18.2 / BR-18.1
    l1 = kpis(block(client, login(client, L1_020), GS))
    assert l1['ACA-01']['l1']['achievement'] == 80.0 and l1['ACA-01']['self']['level'] == '3A'


@pytest.mark.req('PM-29@INC-6')
def test_sync_never_overwrites_a_box_its_owner_typed(client, db):
    open_mid_year(db)
    submit_goals(db, 'EMP-022')
    me = login(client, EMP_022)
    _feed(client, me, 'COM-03', 15)
    b = block(client, me, GS)
    assert put_side(client, me, GS, 'Employee', [{'kpi_code': 'COM-03', 'achievement': 14}], b['revision']).status_code == 200
    assert _feed(client, me, 'COM-03', 16) == {'self': 0, 'l1': 1}              # employee typed 14: kept; L1 box follows
    x = lines(db, sheet(db, 'EMP-022'))['COM-03']
    assert (x.my_self_achievement, x.my_self_ach_edited, x.my_l1_achievement) == (14, 'Y', 16)


@pytest.mark.br('BR-43.1')
@pytest.mark.req('DR-21@INC-6', 'PM-18')
def test_when_the_employee_can_self_rate(client, db):
    open_mid_year(db, dt.date(2026, 5, 31))
    me = login(client, EMP_022)
    submit_goals(db, 'EMP-022')
    early = block(client, me, GS)
    assert early['blocked']['save_self'] == 'Mid-Year mở từ 01/06/2026' and early['banner'] == 'Mid-Year mở từ 01/06/2026'
    go(db, dt.date(2026, 6, 1))
    other = block(client, login(client, 'tram.ln.032@growthgroup.demo'), 'GS-2026-032')            # still Assigned
    assert other['blocked']['save_self'] == 'Nộp mục tiêu ở menu 3 trước khi tự đánh giá Mid-Year'
    go(db, dt.date(2026, 7, 31))                                                   # after 20/06: late but allowed
    assert rate(client, me, GS, 'Employee')['status'] == 'MY Self-Rated'
    for who in (L1_020, CAHR_C01, CHR_004):                                        # PM-18: only the employee himself
        h = login(client, who)
        b = block(client, h, GS)
        assert 'save_self' not in b['allowed_actions']
        assert put_side(client, h, GS, 'Employee', [], b['revision']).status_code == 403


def test_submit_needs_every_kpi_and_a_note_for_another_level(client, db):
    """BR-19.1 and DR-18 made like Year-End (brief INC-06): no partial Submit; a level other than the suggestion needs a
    nhận xét; a level switched off is refused (DR-27); a stale page is refused (DR-05)."""
    open_mid_year(db)
    submit_goals(db, 'EMP-022')
    me = login(client, EMP_022)
    fill_summary(client, me, GS, 'Employee')                    # the Tổng kết boxes are filled: only the KPI rules speak here
    b = block(client, me, GS)
    part = put_side(client, me, GS, 'Employee', [{'kpi_code': 'ACA-01', 'achievement': 80, 'level': '3A'}], b['revision'], submit=True)
    assert part.status_code == 409 and part.json()['code'] == 'BR-19.1' and len(part.json()['fields']) == 10
    rows = rows_from(client, me, block(client, me, GS), 'Employee', picks={'ACA-02': ('1A', None)})
    b = block(client, me, GS)
    nonote = put_side(client, me, GS, 'Employee', rows, b['revision'], submit=True)
    assert nonote.status_code == 409 and nonote.json()['code'] == 'DR-18' and list(nonote.json()['fields']) == ['ACA-02']
    stale = put_side(client, me, GS, 'Employee', rows, b['revision'] - 1)
    assert stale.status_code == 409 and stale.json()['code'] == 'DR-05'
    bad = put_side(client, me, GS, 'Employee', [{'kpi_code': 'ACA-01', 'level': '9Z'}], block(client, me, GS)['revision'])
    assert bad.status_code == 409 and 'ACA-01' in bad.json()['fields']
    rows = [{**r, 'note': 'Tự chọn cao hơn gợi ý: giáo án học kỳ 1 nộp sớm'} if r['kpi_code'] == 'ACA-02' else r for r in rows]
    ok = put_side(client, me, GS, 'Employee', rows, block(client, me, GS)['revision'], submit=True)
    assert ok.status_code == 200, ok.text
    assert kpis(ok.json())['ACA-02']['self']['note'].startswith('Tự chọn cao hơn')


@pytest.mark.req('PM-29@INC-6')
def test_a_page_opened_before_the_sync_cannot_wipe_the_number(client, db):
    """Review G4.6 F1: the sync counts as a change of the goal sheet (revision + 1), so a menu 6 page opened before it
    is refused (DR-05) instead of saving its empty COM-03 back over the LMS number."""
    open_mid_year(db)
    submit_goals(db, 'EMP-022')
    me = login(client, EMP_022)
    old = block(client, me, GS)
    assert kpis(old)['COM-03']['self']['achievement'] is None
    assert _feed(client, me, 'COM-03', 15) == {'self': 1, 'l1': 1}
    stale = put_side(client, me, GS, 'Employee', [{'kpi_code': 'COM-03', 'achievement': None},
                                                  {'kpi_code': 'ACA-01', 'achievement': 80, 'level': '3A'}], old['revision'])
    assert stale.status_code == 409 and stale.json()['code'] == 'DR-05'
    x = lines(db, sheet(db, 'EMP-022'))['COM-03']
    assert (x.my_self_achievement, x.my_self_ach_edited) == (15, 'N')
    fresh = block(client, me, GS)
    assert fresh['revision'] > old['revision'] and kpis(fresh)['COM-03']['self']['achievement'] == 15.0
