"""INC-6 CR-025: trả lời comment (BR-16.5; nhiều tầng: test_inc6_cr026_replies.py): TS-09.2, BR-16.3 (who is told), BR-16.4 (window), PM-20, VIS-1.
The talk of EMP-039 (C02): L1 EMP-037 writes, EMP-039 and Campus HR C02 EMP-041 reply."""
import datetime as dt

import pytest
from inc6_helpers import (
    CAHR_C01,
    CAHR_C02,
    EMP_039,
    L1_037,
    block,
    comment,
    find_comment,
    go,
    kpis,
    login,
    open_mid_year,
    reply,
    told,
)
from sqlalchemy import select

from app.data.feedback_tables import Feedback

GS, OTHER_GS = 'GS-2026-039', 'GS-2026-038'


def _root(client, h, text: str, kpi: str | None = 'ACA-01', gs: str = GS) -> int:
    """Write a comment (must pass) and return its id."""
    r = comment(client, h, gs, text, kpi)
    assert r.status_code == 200, r.text
    b = r.json()
    return (kpis(b)[kpi]['comments'] if kpi else b['comments'])[-1]['id']


def _news(db, before: int) -> list[str]:
    return sorted(n.recipient_emp for n in told(db, 'MY_COMMENT_NEW')[before:])


@pytest.mark.ts('TS-09.2')
@pytest.mark.br('BR-16.5', 'BR-16.3')
@pytest.mark.req('PM-20', 'VIS-1')
def test_ts09_2_a_reply_to_a_reply_hangs_under_it(client, db):
    open_mid_year(db, dt.date(2026, 6, 10))
    l1, emp = login(client, L1_037), login(client, EMP_039)
    root = _root(client, l1, 'Điểm dự giờ còn dưới chuẩn, em xem lại phần hoạt động nhóm.')
    n = len(told(db, 'MY_COMMENT_NEW'))
    r1 = reply(client, emp, GS, root, 'Dạ em đã đăng ký dự giờ lại tháng 6.')
    assert r1.status_code == 200, r1.text
    first = kpis(r1.json())['ACA-01']['comments'][0]['replies'][0]
    assert _news(db, n) == ['EMP-037']                                           # BR-16.3: the other people of the talk
    n = len(told(db, 'MY_COMMENT_NEW'))
    r2 = reply(client, l1, GS, first['id'], 'Cảm ơn em, thầy sẽ dự giờ ngày 20/06.')    # a reply to a reply (CR-026: tier 2)
    assert r2.status_code == 200, r2.text
    assert _news(db, n) == ['EMP-039']
    b = block(client, emp, GS)
    aca = kpis(b)['ACA-01']
    assert [c['id'] for c in aca['comments']] == [root]                           # one root; the replies hang under it
    mine = aca['comments'][0]['replies']
    assert [(x['emp_code'], x['kpi_code'], x['content'], x['depth']) for x in mine] == [
        ('EMP-039', 'ACA-01', 'Dạ em đã đăng ký dự giờ lại tháng 6.', 1)]
    assert [(x['emp_code'], x['kpi_code'], x['content'], x['depth']) for x in mine[0]['replies']] == [
        ('EMP-037', 'ACA-01', 'Cảm ơn em, thầy sẽ dự giờ ngày 20/06.', 2)]
    assert aca['comment_count'] == 3 and b['counts']['comments'] == 3            # replies are counted (BR-16.5)
    rows = list(db.scalars(select(Feedback).where(Feedback.goal_sheet_id == GS, Feedback.phase == 'MY').order_by(Feedback.feedback_id)))
    assert [(f.parent_id, f.kpi_code) for f in rows] == [(None, 'ACA-01'), (root, 'ACA-01'), (first['id'], 'ACA-01')]
    assert b['status'] == 'Goal Submitted'                                       # BR-16.2 stays true for replies


@pytest.mark.br('BR-16.5', 'BR-16.3')
@pytest.mark.req('PM-20')
def test_a_reply_takes_the_kpi_of_the_root_and_makes_an_hr_part_of_the_talk(client, db):
    open_mid_year(db, dt.date(2026, 6, 10))
    l1, hr = login(client, L1_037), login(client, CAHR_C02)
    root = _root(client, l1, 'Nửa năm đầu em làm tốt phần giáo án.', None)       # comment chung
    n = len(told(db, 'MY_COMMENT_NEW'))
    r = reply(client, hr, GS, root, 'Tháng 7 có khóa bồi dưỡng dự giờ.', kpi='ACA-02')    # the KPI in the body is ignored
    assert r.status_code == 200, r.text
    got = r.json()['comments'][0]['replies'][0]
    assert (got['kpi_code'], got['role']) == (None, 'Campus HR') and kpis(r.json())['ACA-02']['comments'] == []
    assert _news(db, n) == ['EMP-037', 'EMP-039']                                # the HR is the writer: never told
    n = len(told(db, 'MY_COMMENT_NEW'))
    _root(client, l1, 'Thêm một ý nữa.', None)
    assert _news(db, n) == ['EMP-039', 'EMP-041']                                # the HR replied, so he is in the talk now
    assert block(client, l1, GS)['counts']['comments'] == 3


@pytest.mark.br('BR-16.5', 'BR-16.4')
@pytest.mark.req('PM-20')
def test_a_reply_follows_the_rules_of_a_comment(client, db):
    open_mid_year(db, dt.date(2026, 6, 10))
    l1, emp, stranger = login(client, L1_037), login(client, EMP_039), login(client, CAHR_C01)
    root = _root(client, l1, 'Gốc.')
    assert reply(client, emp, GS, root, '   ').status_code == 409
    assert reply(client, emp, GS, root, 'x' * 1001).status_code == 409           # up to 1.000 letters
    ok = reply(client, emp, GS, root, 'x' * 1000)
    assert ok.status_code == 200 and block(client, emp, GS)['counts']['comments'] == 2
    assert reply(client, stranger, GS, root, 'Campus HR C01 không ở C02.').status_code == 403
    assert reply(client, emp, GS, 987654, 'Không có comment này.').status_code == 404
    elsewhere = _root(client, l1, 'Gốc của goal sheet khác.', gs=OTHER_GS)
    bad = reply(client, emp, GS, elsewhere, 'Sai goal sheet.')
    assert bad.status_code == 409 and 'cùng goal sheet' in bad.json()['message']
    note = Feedback(goal_sheet_id=GS, kpi_code='ACA-01', phase='MY-SELF', from_emp_code='EMP-039', from_role='Employee',
                    content='Nhận xét khi chọn khác mức gợi ý', created_at=dt.datetime.now(dt.UTC))
    db.add(note)
    db.flush()
    assert reply(client, emp, GS, note.feedback_id, 'Đây không phải comment.').status_code == 404
    go(db, dt.date(2026, 10, 1))
    late = reply(client, emp, GS, root, 'Muộn mất rồi.')
    assert late.status_code == 409 and late.json()['code'] == 'BR-16.4'          # from 01/10 read only
    b = block(client, emp, GS)
    assert 'comment' not in b['allowed_actions'] and b['counts']['comments'] == 2 and len(find_comment(b, root)['replies']) == 1


@pytest.mark.br('BR-16.5')
def test_replies_are_never_edited_or_deleted(client, db):
    open_mid_year(db, dt.date(2026, 6, 10))
    emp = login(client, EMP_039)
    root = _root(client, login(client, L1_037), 'Gốc.')
    assert reply(client, emp, GS, root, 'Trả lời của em.').status_code == 200
    for method in (client.put, client.patch):                                     # no edit and no delete route exists
        assert method(f'/api/goal-sheets/{GS}/comments/{root}', json={'content': 'Sửa'}, headers=emp).status_code in (404, 405)
    assert client.delete(f'/api/goal-sheets/{GS}/comments/{root}', headers=emp).status_code in (404, 405)
    assert block(client, emp, GS)['counts']['comments'] == 2
