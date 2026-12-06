"""CR-028 mục 2 (decision 0031 B2): the five boxes of the tab Tổng kết are required for the Submit of each side of the
Mid-Year. A draft may still be saved with empty boxes; the Submit is refused with every empty box named, together with
the KPI still missing, in one answer. EMP-022 (C01, L1 EMP-020); sample data never leaves a submitted box empty."""
import pytest
from inc6_helpers import (
    EMP_022,
    L1_020,
    assert_no_empty_box_after_submit,
    block,
    fill_summary,
    login,
    open_mid_year,
    put_side,
    rate,
    rows_from,
    save_summary,
    submit_goals,
)

GS = 'GS-2026-022'
ALL = ['summary.achievements', 'summary.action_plan', 'summary.challenges', 'summary.improvements', 'summary.strengths']


def _ready(client, db):
    open_mid_year(db)
    submit_goals(db, 'EMP-022')
    return login(client, EMP_022), login(client, L1_020)


@pytest.mark.br('BR-47.1')
@pytest.mark.req('PM-18')
def test_the_employee_submit_needs_the_five_boxes(client, db):
    me, _ = _ready(client, db)
    b = block(client, me, GS)
    rows = rows_from(client, me, b, 'Employee')
    empty = put_side(client, me, GS, 'Employee', rows, b['revision'], submit=True)
    assert (empty.status_code, empty.json()['code']) == (409, 'BR-47.1')
    assert sorted(empty.json()['fields']) == ALL and empty.json()['message'] == 'Chưa Submit được: 5 nhận xét tổng kết cần bổ sung'
    assert empty.json()['fields']['summary.strengths'] == 'Nhập "Điểm mạnh" trước khi Submit'
    assert block(client, me, GS)['status'] == 'Goal Submitted'                    # nothing moved
    spaces = save_summary(client, me, GS, 'Employee', block(client, me, GS)['revision'], achievements='Xong việc học kỳ 1.',
                          strengths='   ', challenges='Lớp đông.', improvements='Quản lý thời gian.', action_plan='Học thêm.')
    assert spaces.status_code == 200                                              # a draft with an empty box is still saved
    b = block(client, me, GS)
    left = put_side(client, me, GS, 'Employee', rows, b['revision'], submit=True)
    assert list(left.json()['fields']) == ['summary.strengths']                   # spaces only = empty
    fill_summary(client, me, GS, 'Employee', {'strengths': 'Chủ động.'})
    ok = put_side(client, me, GS, 'Employee', rows, block(client, me, GS)['revision'], submit=True)
    assert ok.status_code == 200, ok.text
    assert ok.json()['status'] == 'MY Self-Rated' and ok.json()['summary']['self']['strengths'] == 'Chủ động.'


@pytest.mark.br('BR-47.1')
@pytest.mark.req('PM-28')
def test_the_l1_submit_needs_them_too_and_every_gap_is_told_at_once(client, db):
    me, l1 = _ready(client, db)
    rate(client, me, GS, 'Employee')
    b = block(client, l1, GS)
    both = put_side(client, l1, GS, 'L1', [], b['revision'], submit=True)          # the L1 box of Manual KPI is prefilled, levels are not
    body = both.json()
    assert both.status_code == 409 and body['code'] == 'BR-19.1'                   # a KPI gap keeps its own code
    kpi = [k for k in body['fields'] if not k.startswith('summary.')]
    assert kpi and sorted(k for k in body['fields'] if k.startswith('summary.')) == ALL
    assert body['message'] == f'Chưa Submit được: {len(kpi)} KPI và 5 nhận xét tổng kết cần bổ sung'
    fill_summary(client, l1, GS, 'L1')
    out = rate(client, l1, GS, 'L1')
    assert out['status'] == 'MY Manager-Rated' and all(out['summary']['l1'][k] for k in ('achievements', 'action_plan'))


def test_the_2025_sample_data_has_no_empty_box(db):
    """Seed L4: the 43 goal sheets of 2025 are MY Completed; both sides of each have the five boxes (sample text)."""
    assert_no_empty_box_after_submit(db)
