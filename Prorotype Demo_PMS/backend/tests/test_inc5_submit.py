"""INC-5 SP4 view and submit goals (brief INC-05 AC-4): BR-15.1 (Submit on only after the employee opened every rubric),
PM-17 (Employee X on his own goal sheet; L1 / Campus HR / Corporate HR read only), DR-05 (stale page refused)."""
import datetime as dt

import pytest
from conftest import login
from inc5_helpers import CAHR_C01, CHR_004, EMP_022, L1_020, detail, go, goals_2026, listing, sheet, view_all


@pytest.mark.br('BR-15.1')
@pytest.mark.req('PM-17', 'TR-goal_sheet.submit_goal>goal_submitted')
def test_submit_only_after_every_rubric_is_opened_by_the_employee(client, db):
    goals_2026(db)
    go(db, dt.date(2026, 3, 1))
    gs = sheet(db, 'EMP-022')
    me, l1 = login(client, EMP_022), login(client, L1_020)
    d = detail(client, me, gs.goal_sheet_id)
    assert d['owner'] and d['viewed_count'] == 0 and d['kpi_count'] == 11 and 'submit' not in d['allowed_actions']
    assert d['blocked']['submit'].startswith('Mở rubric của 11 KPI còn lại trước khi Submit')
    first = d['kras'][0]['kpis'][0]['kpi_code']
    by_l1 = client.post(f'/api/goal-sheets/{gs.goal_sheet_id}/rubric-viewed', json={'kpi_code': first}, headers=l1).json()
    assert by_l1['counted'] is False and by_l1['viewed_count'] == 0           # L1 opening it does not count
    assert detail(client, l1, gs.goal_sheet_id)['viewed_count'] is None       # only the employee sees his own marks
    early = client.post(f'/api/goal-sheets/{gs.goal_sheet_id}/submit', json={'revision': d['revision']}, headers=me)
    assert early.status_code == 409 and early.json()['code'] == 'BR-15.1'
    view_all(client, me, d)
    d = detail(client, me, gs.goal_sheet_id)
    assert d['viewed_count'] == 11 and 'submit' in d['allowed_actions']
    ok = client.post(f'/api/goal-sheets/{gs.goal_sheet_id}/submit', json={'revision': d['revision']}, headers=me)
    assert ok.status_code == 200, ok.text
    out = ok.json()
    assert out['status'] == 'Goal Submitted' and out['submitted_at'] == '2026-03-01' and out['submitted_by'] == 'Cao Minh Quân'
    again = client.post(f'/api/goal-sheets/{gs.goal_sheet_id}/submit', json={'revision': out['revision']}, headers=me)
    assert again.status_code == 409


@pytest.mark.req('PM-17')
def test_l1_and_hr_only_read(client, db):
    goals_2026(db)
    gs = sheet(db, 'EMP-022')
    for who in (L1_020, CAHR_C01, CHR_004):
        h = login(client, who)
        d = detail(client, h, gs.goal_sheet_id)
        assert 'submit' not in d['allowed_actions'] and not d['owner']
        assert client.post(f'/api/goal-sheets/{gs.goal_sheet_id}/submit', json={'revision': d['revision']}, headers=h).status_code == 403
    rows = listing(client, login(client, L1_020))['rows']
    assert {(r['emp_code'], r['relation']) for r in rows} == {('EMP-020', 'Của tôi'), ('EMP-021', 'Direct report'),   # DR-36
                                                            ('EMP-022', 'Direct report'), ('EMP-023', 'Direct report')}


def test_a_stale_page_cannot_submit(client, db):
    """DR-05 on the goal sheet (revision): e.g. a re-apply happened while the employee had the page open."""
    goals_2026(db)
    gs = sheet(db, 'EMP-022')
    me = login(client, EMP_022)
    d = detail(client, me, gs.goal_sheet_id)
    view_all(client, me, d)
    stale = client.post(f'/api/goal-sheets/{gs.goal_sheet_id}/submit', json={'revision': d['revision'] - 1}, headers=me)
    assert stale.status_code == 409 and stale.json()['code'] == 'DR-05'
