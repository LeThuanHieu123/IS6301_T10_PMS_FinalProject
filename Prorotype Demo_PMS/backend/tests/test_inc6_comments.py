"""INC-6 comment Mid-Year (brief INC-06 AC-4): TS-09.1, BR-16.1 - BR-16.4, BR-32.5, VIS-1, PM-20, BR-36.9@INC-6 and
decision 0026 B2 (who is told: the employee and the person rating always, an HR once he has commented)."""
import datetime as dt

import pytest
from inc6_helpers import (
    CAHR_C01,
    CAHR_C01_075,
    CAHR_C02,
    CHR_004,
    EMP_039,
    L1_037,
    block,
    comment,
    go,
    kpis,
    login,
    open_mid_year,
    rate,
    sheet,
    told,
)
from sqlalchemy import select

from app.data.feedback_tables import Feedback

GS = 'GS-2026-039'


def _say(client, db, h, text: str, kpi: str | None = None) -> list[str]:
    """Write one comment (must pass) and return who was told about it (MY_COMMENT_NEW)."""
    before = len(told(db, 'MY_COMMENT_NEW'))
    r = comment(client, h, GS, text, kpi)
    assert r.status_code == 200, r.text
    return sorted(n.recipient_emp for n in told(db, 'MY_COMMENT_NEW')[before:])


@pytest.mark.ts('TS-09.1')
@pytest.mark.br('BR-16.1', 'BR-16.2', 'BR-16.3', 'BR-16.4', 'BR-32.5')
@pytest.mark.req('VIS-1', 'PM-20')
def test_ts09_1_comments_in_c02(client, db):
    open_mid_year(db, dt.date(2026, 6, 10))
    l1, emp, hr = login(client, L1_037), login(client, EMP_039), login(client, CAHR_C02)
    status = sheet(db, 'EMP-039').status
    assert _say(client, db, l1, 'Điểm dự giờ còn dưới chuẩn, em xem lại phần hoạt động nhóm.', 'ACA-01') == ['EMP-039']
    assert _say(client, db, l1, 'Nửa năm đầu em làm tốt phần giáo án.') == ['EMP-039']     # HR not in the talk yet
    assert _say(client, db, emp, 'Dạ em đã đăng ký dự giờ lại tháng 6.', 'ACA-01') == ['EMP-037']
    assert _say(client, db, hr, 'Tháng 7 có khóa bồi dưỡng dự giờ.') == ['EMP-037', 'EMP-039']
    assert sheet(db, 'EMP-039').status == status == 'Goal Submitted'               # BR-16.2: 4 comments, status unchanged
    rate(client, emp, GS, 'Employee')
    rate(client, l1, GS, 'L1')
    assert _say(client, db, emp, 'Em cảm ơn thầy.') == ['EMP-037', 'EMP-041']      # after the L1 Submit; HR is in the talk
    b = block(client, emp, GS)
    aca = kpis(b)['ACA-01']['comments']
    assert [(c['emp_code'], c['role']) for c in aca] == [('EMP-037', 'L1 Manager'), ('EMP-039', 'Employee')]
    assert [(c['emp_code'], c['role']) for c in b['comments']] == [('EMP-037', 'L1 Manager'), ('EMP-041', 'Campus HR'),
                                                                   ('EMP-039', 'Employee')]
    assert all(c['at'] for c in aca) and b['counts']['comments'] == 5
    assert status == 'Goal Submitted' and not {'yes', 'no', 'respond'} & set(b['allowed_actions'])     # BR-16.2
    go(db, dt.date(2026, 9, 30))
    assert _say(client, db, hr, 'Còn mở tới 30/09.') == ['EMP-037', 'EMP-039']
    go(db, dt.date(2026, 10, 1))
    late = comment(client, emp, GS, 'Thử comment ngày 01/10.')
    assert late.status_code == 409 and late.json()['code'] == 'BR-16.4'
    b = block(client, emp, GS)
    assert 'comment' not in b['allowed_actions'] and b['counts']['comments'] == 6     # read only, history kept


@pytest.mark.br('BR-36.9@INC-6')
@pytest.mark.req('PM-20')
def test_comment_scope(client, db):
    open_mid_year(db)
    gs075 = sheet(db, 'EMP-075').goal_sheet_id                                     # a Campus HR of C01
    other_hr = login(client, CAHR_C01)
    assert client.get(f'/api/goal-sheets/{gs075}/mid-year', headers=other_hr).status_code == 403
    assert comment(client, other_hr, gs075, 'Không được.').status_code == 403
    assert comment(client, login(client, CHR_004), gs075, 'Corporate HR làm việc HR trên goal sheet của Campus HR.').status_code == 200
    own = comment(client, login(client, CAHR_C01_075), gs075, 'Em trả lời với tư cách nhân viên.')
    assert own.status_code == 200
    roles = [f.from_role for f in db.scalars(select(Feedback).where(Feedback.goal_sheet_id == gs075).order_by(Feedback.feedback_id))]
    assert roles == ['Corporate HR', 'Employee']                                   # own goal sheet: Employee only (DR-29)
    assert comment(client, login(client, L1_037), GS, '').status_code == 409
    assert comment(client, login(client, L1_037), GS, 'x' * 1001).status_code == 409


def test_comments_open_on_01_06_not_before(client, db):
    open_mid_year(db, dt.date(2026, 5, 31))
    r = comment(client, login(client, L1_037), GS, 'Sớm quá.')
    assert r.status_code == 409 and r.json()['message'] == 'Comment Mid-Year mở từ 01/06/2026'
