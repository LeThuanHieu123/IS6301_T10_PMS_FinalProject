"""INC-6 SP6 L1 rating Mid-Year (brief INC-06 AC-3): TS-36.2, BR-43.2 (after the self rating), BR-36.7 (the employee
sees the L1 box once the L1 submitted), PM-28, PM-19 (who sees the self rating), statuses.yaml submit_my_l1."""
import pytest
from inc6_helpers import (
    CAHR_C01,
    CHR_004,
    EMP_022,
    L1_020,
    block,
    fill_summary,
    kpis,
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


def _ready(client, db):
    open_mid_year(db)
    submit_goals(db, 'EMP-022')
    me = login(client, EMP_022)
    client.post('/api/demo/achievements', json={'goal_sheet_id': GS, 'kpi_code': 'COM-03', 'phase': 'MY', 'value': 15}, headers=me)
    client.post('/api/demo/achievements/sync', json={'phase': 'MY'}, headers=me)
    return me


@pytest.mark.ts('TS-36.2')
@pytest.mark.br('BR-43.2', 'BR-36.7')
@pytest.mark.req('PM-28', 'TR-goal_sheet.submit_my_l1>my_manager_rated')
def test_ts36_2_l1_moves_the_manager_box_then_submits(client, db):
    me = _ready(client, db)
    l1 = login(client, L1_020)
    b = block(client, l1, GS)
    assert b['viewer'] == 'L1' and b['blocked']['save_l1'] == 'Chờ nhân viên Submit tự đánh giá Mid-Year (BR-43.2)'
    assert put_side(client, l1, GS, 'L1', [], b['revision']).status_code == 409
    rate(client, me, GS, 'Employee', typed={'ACA-01': 80})
    b = block(client, l1, GS)
    assert 'save_l1' in b['allowed_actions'] and kpis(b)['COM-03']['l1']['achievement'] == 15.0
    s = suggest(client, l1, GS, 'L1', 'COM-03', 12).json()
    assert (s['progress'], s['suggested'], s['milestone']['reached']) == (80.0, '4B', False)
    draft = put_side(client, l1, GS, 'L1', [{'kpi_code': 'COM-03', 'achievement': 12, 'level': '4B'}], b['revision'])
    assert draft.status_code == 200
    seen = kpis(block(client, me, GS))['COM-03']
    assert seen['l1'] is None and seen['bar']['source'] == 'self'                  # L1 draft: only the person rating
    out = rate(client, l1, GS, 'L1', typed={'COM-03': 12})
    assert out['status'] == 'MY Manager-Rated' and out['l1_side']['submitted_by'] == 'Lâm Thị Thu'
    assert sheet(db, 'EMP-022').my_l1_submitted_by == 'EMP-020'
    assert [n.recipient_emp for n in told(db, 'MY_L1_SUBMITTED')] == ['EMP-022']
    after = kpis(block(client, me, GS))['COM-03']
    assert (after['l1']['achievement'], after['l1']['level'], after['bar']['source']) == (12.0, '4B', 'l1')   # BR-17.4
    assert put_side(client, l1, GS, 'L1', [], out['revision']).status_code == 409                          # locked


@pytest.mark.req('PM-19')
def test_who_sees_the_self_rating_and_the_l1_rating(client, db):
    me = _ready(client, db)
    hr, chr_ = login(client, CAHR_C01), login(client, CHR_004)
    b = block(client, me, GS)
    put_side(client, me, GS, 'Employee', [{'kpi_code': 'ACA-01', 'achievement': 80, 'level': '3A'}], b['revision'])
    for h in (login(client, L1_020), hr, chr_):                                     # self draft: only the employee
        assert kpis(block(client, h, GS))['ACA-01']['self'] is None
    rate(client, me, GS, 'Employee', typed={'ACA-01': 80})
    for h in (login(client, L1_020), hr, chr_):
        x = block(client, h, GS)
        assert kpis(x)['ACA-01']['self']['achievement'] == 80.0 and x['self_side']['visible']
    assert kpis(block(client, hr, GS))['ACA-01']['l1'] is None                      # L1 not submitted yet
    rate(client, login(client, L1_020), GS, 'L1')
    assert kpis(block(client, hr, GS))['ACA-01']['l1']['level'] is not None


def test_l1_other_level_needs_a_note(client, db):
    """DR-18 for the L1 too (Sample_Calculation COM-02: L1 picks 3B over the suggested 4A with a reason)."""
    me = _ready(client, db)
    rate(client, me, GS, 'Employee')
    l1 = login(client, L1_020)
    fill_summary(client, l1, GS, 'L1')                          # the Tổng kết boxes are filled: only DR-18 speaks here
    rows = rows_from(client, l1, block(client, l1, GS), 'L1', typed={'COM-02': 90}, picks={'COM-02': ('3B', None)})
    r = put_side(client, l1, GS, 'L1', rows, block(client, l1, GS)['revision'], submit=True)
    assert r.status_code == 409 and r.json()['code'] == 'DR-18' and list(r.json()['fields']) == ['COM-02']
    note = '2 khiếu nại trễ do lỗi hệ thống email, không do giáo viên'
    rows = [{**x, 'note': note} if x['kpi_code'] == 'COM-02' else x for x in rows]
    ok = put_side(client, l1, GS, 'L1', rows, block(client, l1, GS)['revision'], submit=True)
    assert ok.status_code == 200, ok.text
    com02 = kpis(block(client, me, GS))['COM-02']['l1']
    assert (com02['suggested'], com02['level'], com02['note']) == ('4A', '3B', note)
