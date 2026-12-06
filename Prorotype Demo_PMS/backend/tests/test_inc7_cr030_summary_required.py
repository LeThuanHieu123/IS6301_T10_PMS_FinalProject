"""CR-030 (BR-47.5; decision 0031 E4, decision 0033 B0, B4): Year-End reuses the tab Tổng kết, its 5th box is Kế hoạch năm
tới, and the Year-End Submit of each side (self rating and L1 rating) needs the five nhận xét tổng kết like BR-47.1 at
Mid-Year. A draft may still be saved with an empty one; the Submit is refused with every empty one named, together with
the KPI still missing, in one answer counted in nhận xét. EMP-022 (C01, L1 EMP-020); sample data never leaves one empty."""
import datetime as dt

import pytest
from inc7a_helpers import put_self, rows_from
from inc7b_helpers import EMP_022, GS_022, L1_020, block, fill_summary, go, login, put_l1, sample_l1_rows, self_022, year_end_2026
from sqlalchemy import select

from app.data.feedback_tables import ReviewSummary
from app.data.goal_tables import GoalSheet
from app.scenarios.inc7b_yearend import ye_late_2026
from app.services.midyear.summary import BOXES

ALL = ['summary.achievements', 'summary.action_plan', 'summary.challenges', 'summary.improvements', 'summary.strengths']


@pytest.mark.br('BR-47.5')
@pytest.mark.req('PM-19@INC-7')
def test_the_year_end_self_submit_needs_the_five_nhan_xet(client, db):
    year_end_2026(db)                                            # 15/10/2026: EMP-022 has not self-rated yet
    me = login(client, EMP_022)
    b = block(client, me)
    rows = rows_from(client, me, b)
    empty = put_self(client, me, GS_022, rows, b['revision'], submit=True)
    assert (empty.status_code, empty.json()['code']) == (409, 'BR-47.5')
    assert empty.json()['message'] == 'Chưa Submit được: 5 nhận xét tổng kết cần bổ sung' and sorted(empty.json()['fields']) == ALL
    assert empty.json()['fields']['summary.action_plan'] == 'Nhập "Kế hoạch năm tới" trước khi Submit'
    assert block(client, me)['status'] == 'MY Completed'                         # nothing moved
    fill_summary(client, me, GS_022, 'Employee', {'strengths': '   '})
    left = put_self(client, me, GS_022, rows, block(client, me)['revision'], submit=True)
    assert list(left.json()['fields']) == ['summary.strengths']                  # spaces only = empty, a draft is still saved
    fill_summary(client, me, GS_022, 'Employee', {'strengths': 'Chủ động cả năm.'})
    ok = put_self(client, me, GS_022, rows, block(client, me)['revision'], submit=True)
    assert ok.status_code == 200, ok.text
    assert ok.json()['status'] == 'YE Self-Rated' and ok.json()['summary']['self']['strengths'] == 'Chủ động cả năm.'


@pytest.mark.br('BR-47.5')
@pytest.mark.req('PM-21')
def test_the_year_end_l1_submit_needs_them_too_and_every_gap_is_told_at_once(client, db):
    year_end_2026(db)
    self_022(db)
    go(db, dt.date(2026, 11, 5))
    l1 = login(client, L1_020)
    both = put_l1(client, l1, GS_022, [], block(client, l1)['revision'], submit=True)   # levels and nhận xét all missing
    body = both.json()
    kpi = [f for f in body['fields'] if not f.startswith('summary.')]
    assert (both.status_code, body['code']) == (409, 'BR-19.1') and len(kpi) == 11
    assert body['message'] == 'Chưa Submit được: 11 KPI và 5 nhận xét tổng kết cần bổ sung'
    only = put_l1(client, l1, GS_022, sample_l1_rows(), block(client, l1)['revision'], submit=True)
    assert (only.json()['code'], sorted(only.json()['fields'])) == ('BR-47.5', ALL)
    fill_summary(client, l1, GS_022, 'L1')
    ok = put_l1(client, l1, GS_022, [], block(client, l1)['revision'], submit=True)
    assert ok.status_code == 200, ok.text
    assert ok.json()['status'] == 'Pre-Normalized'


@pytest.mark.br('BR-47.5')
def test_sample_data_never_submits_year_end_without_its_nhan_xet(client, db):
    """Seed L5 (Year-End 2025) and the INC-7 scenarios: every side that submitted has five non-empty nhận xét tổng kết."""
    ye_late_2026(db)
    sent = {'YE Self-Rated', 'YE Manager-Rated', 'YE Manager-Missing', 'Pre-Normalized', 'Normalized', 'Published'}
    for gs in db.scalars(select(GoalSheet).where(GoalSheet.status.in_(sent))):
        sides = ['Employee'] if gs.self_missing != 'Y' else []
        if gs.status not in ('YE Self-Rated', 'YE Manager-Missing'):
            sides.append('L1')
        for side in sides:
            row = db.scalar(select(ReviewSummary).where(ReviewSummary.goal_sheet_id == gs.goal_sheet_id,
                                                        ReviewSummary.phase == 'YE', ReviewSummary.side == side))
            assert row is not None and all((getattr(row, k) or '').strip() for k in BOXES), (gs.goal_sheet_id, side)
